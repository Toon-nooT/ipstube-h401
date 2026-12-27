const fs = require('fs');
const { Transform } = require('stream');
const { src, dest, series } = require('gulp');
const htmlmin = require('gulp-htmlmin');
const cleancss = require('gulp-clean-css');
const uglify = require('gulp-uglify');
const gzip = require('gulp-gzip');
const inline = require('gulp-inline');
const inlineImages = require('gulp-css-inline-images');

const dataFolder = '../data';
const srcFolder = 'src';

function clean(done) {
    for (const file of fs.readdirSync(dataFolder)) {
        if (file.endsWith('.gz')) {
            fs.rmSync(dataFolder + '/' + file);
        }
    }
    done();
}

// What nearly all pages have. The firmware serves these once, as /common.js and with /theme.css: in each page they took 9 KB more of it.
const common = ['theme.js', 'secrets.js', 'element-change-throttle.js'];

function shareCommon() {
    return new Transform({
        objectMode: true,
        transform(file, encoding, done) {
            if (file.basename !== 'app.html') {      // Its own part: it's in the file system, so it can be older than the firmware
                file.contents = Buffer.from(file.contents.toString()
                    .replace(/<script src="\/theme\.js"><\/script>/, '<script src="/common.js"></script>')
                    .replace(/<script src="\/(secrets|element-change-throttle)\.js"><\/script>|<link rel="stylesheet" href="\/secrets\.css">/g, ''));
            }
            done(null, file);
        }
    });
}

// Several files as one
function together(name) {
    const parts = [];
    let last;
    return new Transform({
        objectMode: true,
        transform(file, encoding, done) { parts.push(file.contents); last = file; done(); },
        flush(done) {
            last.basename = name;
            last.contents = Buffer.concat(parts.flatMap((p) => [p, Buffer.from('\n')]));
            done(null, last);
        }
    });
}

function buildfs_common() {
    return src(common.map((f) => srcFolder + '/' + f))
        .pipe(uglify())
        .pipe(together('common.js'))
        .pipe(gzip({ gzipOptions: { level: 9 } }))
        .pipe(dest(dataFolder));
}

function buildfs_inline() {
    return src(srcFolder + '/*.html')
        .pipe(shareCommon())
        .pipe(inline({
            base: srcFolder,
            js: uglify,
            css: [cleancss],
            disabledTypes: ['svg', 'img'],
            ignore: ['/theme.css', '/common.js']   // The firmware serves them, see buildfs_theme() and buildfs_common()
        }))
    	.pipe(inlineImages({
            webRoot: srcFolder
    	}))
        .pipe(htmlmin({
            collapseWhitespace: true,
            removeComments: true,
            minifyCSS: true,
            minifyJS: true
        }))
        .pipe(gzip({ gzipOptions: { level: 9 } }))
        .pipe(dest(dataFolder));
}

// Linked rather than inlined, and built into the firmware, so that the pages and app.html share it and a
// clock that's only had its firmware updated gets it too
function buildfs_theme() {
    return src([srcFolder + '/theme.css', srcFolder + '/secrets.css'])
        .pipe(cleancss())
        .pipe(together('theme.css'))
        .pipe(gzip({ gzipOptions: { level: 9 } }))
        .pipe(dest(dataFolder));
}

exports.clean = clean;
// Built into the firmware like the stylesheet. Gzipped like everything else here, though the PNGs barely shrink,
// so the firmware serves them all the same way.
function buildfs_icons() {
    // Not as text, which is gulp's default and mangles the PNGs
    return src([srcFolder + '/favicon.svg', srcFolder + '/favicon.png', srcFolder + '/apple-touch-icon.png'], { encoding: false })
        .pipe(gzip())
        .pipe(dest(dataFolder));
}

// The live faces' drawing code for the browser, see livefaces.js. In the file system only: the page does without.
function buildfs_live() {
    return src(srcFolder + '/live.wasm', { encoding: false })
        .pipe(gzip())
        .pipe(dest(dataFolder));
}

// The drawings of the nixie tubes, for a clock with extra memory, packed already by tools/facekit/pack-tube.py. And the strokes of
// the live faces' own digits, by live-strokes.py: the clock reads one set from the middle, so that isn't packed. Nor is art.bin, by pack-art.py. And the fair, the films and the diorama, by fair.py, films.py and diorama.py.
function buildfs_tubes() {
    return src([srcFolder + '/tubes.bin.gz', srcFolder + '/strokes.bin', srcFolder + '/art.bin', srcFolder + '/fair.bin.gz', srcFolder + '/films.bin.gz', srcFolder + '/diorama.bin.gz'], { encoding: false })
        .pipe(dest(dataFolder));
}

exports.default = series(clean, buildfs_inline, buildfs_common, buildfs_theme, buildfs_icons, buildfs_live, buildfs_tubes);