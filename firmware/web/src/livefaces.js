/*
 * The live faces on the Files page: the ones the clock draws itself. They're built in, so the clock lists them
 * without a file. They have a part of their own in the list, see facelist.js, can't be deleted, and show themselves moving: live.wasm is the
 * clock's own drawing code, compiled for the browser. Without that file in the clock's file system, or in a
 * browser that can't run it, it's just their names.
 *
 * window.LiveFaces.load(style) -> Promise of { slider: what its own slider is for, set(digits), look(speed, slider),
 *     color(hue, strength), step(), picture(display) } or null
 */
(function () {
	if (window.LiveFaces) {
		return;	// Pages can be loaded twice
	}

	var W = 135, H = 240, SHOWN = '12:345';
	var module = null;	// Promise of the compiled code

	function code() {
		if (!module) {
			module = window.WebAssembly ? fetch('/live.wasm').then(function (res) {
				if (!res.ok) {
					throw new Error('no live.wasm');
				}
				return res.arrayBuffer();
			}).then(function (bytes) { return WebAssembly.compile(bytes); }) : Promise.reject(new Error('no WebAssembly'));
			module.catch(function () {});
		}
		return module;
	}

	// A file of the clock with drawings, unpacked: by the browser, or here if the server doesn't say that it's packed
	var files = {};
	function file(name) {
		if (!files[name]) {
			files[name] = fetch(name).then(function (res) {
				return res.ok ? res : fetch(name + '.gz');
			}).then(function (res) {
				if (!res.ok) {
					throw new Error('no ' + name);
				}
				return res.arrayBuffer();
			}).then(function (data) {
				var b = new Uint8Array(data);
				return b[0] === 0x1f && b[1] === 0x8b ? new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer() : data;
			});
			files[name].catch(function () { delete files[name]; });
		}
		return files[name];
	}

	function load(style) {
		return code().then(function (compiled) { return WebAssembly.instantiate(compiled, {}); }).then(function (instance) {
			var c = instance.exports;
			c._initialize();
			var name = new Uint8Array(c.memory.buffer, c.name(), 32);
			for (var i = 0; i < 32; i++) {
				name[i] = i < style.length ? style.charCodeAt(i) : 0;
			}
			var n = c.style_of();
			if (n < 0) {
				return null;
			}
			function text(at) {
				for (var bytes = new Uint8Array(c.memory.buffer), s = ''; bytes[at]; at++) {
					s += String.fromCharCode(bytes[at]);
				}
				return s;
			}
			var slider = text(c.slider_of(n)), needs = text(c.file_of(n));
			return (needs ? file(needs) : Promise.resolve(null)).then(function (data) {
				if (data) {
					new Uint8Array(c.memory.buffer).set(new Uint8Array(data), c.file_at());
				}
				c.begin(n, (Math.random() * 4294967296) >>> 0);
				return {
					slider: slider,
					set: function (digits) {
						for (var d = 0; d < 6; d++) {
							c.set_glyph(d, digits.charCodeAt(d) || 32);
						}
					},
					look: function (speed, readability) { c.set_look(speed, readability); },
					color: function (hue, strength) { c.set_color(hue, strength); },
					step: function () { c.step(); },
					picture: function (display) {	// As RGBA, for a canvas
						c.render(display, H);
						var from = new Uint16Array(c.memory.buffer, c.picture(display), W * H), to = new Uint8ClampedArray(W * H * 4);
						for (var i = 0, o = 0; i < from.length; i++) {
							var v = (from[i] >> 8) | ((from[i] & 0xff) << 8), r = v >> 11, g = (v >> 5) & 63, b = v & 31;
							to[o++] = (r << 3) | (r >> 2);
							to[o++] = (g << 2) | (g >> 4);
							to[o++] = (b << 3) | (b >> 2);
							to[o++] = 255;
						}
						return new ImageData(to, W, H);
					}
				};
			});
		});
	}

	// ---- The list ----

	var COUNT = 5;	// Displays in a preview

	function show(li, face) {
		var canvas = $('<canvas class="live-thumb" width="' + W * COUNT + '" height="' + H + '"></canvas>')[0];
		$(li).find('a').first().append(canvas);
		var ctx = canvas.getContext('2d'), live = null, timer = null, visible = false, loading = false, frame = 0;

		function tick() {
			if (!document.body.contains(canvas)) {	// The list was built anew
				stop();
				observer.disconnect();
				return;
			}
			live.step();
			live.step();
			frame++;
			live.set('12:3' + Math.floor(frame / 25) % 6 + ' ');
			for (var d = 0; d < COUNT; d++) {
				ctx.putImageData(live.picture(d), d * W, 0);
			}
		}
		function stop() {
			clearInterval(timer);
			timer = null;
		}
		var observer = new IntersectionObserver(function (entries) {
			visible = entries[entries.length - 1].isIntersecting;
			if (!visible) {
				stop();
				return;
			}
			if (live && !timer) {
				timer = setInterval(tick, 80);
			}
			if (live || loading) {
				return;
			}
			loading = true;
			load(face.replace(/_live$/, '')).then(function (loaded) {
				if (!loaded) {
					throw new Error('not in live.wasm');
				}
				live = loaded;
				var saved = window.FaceColor && window.FaceColor.lookOf ? window.FaceColor.lookOf(face) : null;
				if (saved) {
					live.look(saved[2] || 100, saved[3] || 0);
				}
				live.color(saved ? saved[0] : 0, saved ? saved[1] : 0);
				live.set(SHOWN);
				$(canvas).addClass('live-thumb-ready');
				if (visible) {
					timer = setInterval(tick, 80);
				}
			}).catch(function () { $(canvas).remove(); });
		}, { rootMargin: '100px' });
		observer.observe(li);	// The canvas is hidden until there's something on it
	}

	// app.html makes the list, with a delete button for each. A live face has no file to delete.
	function decorateAll() {
		$('#face_files > li').each(function () {
			var links = $(this).find('a'), face = (links.first().attr('onclick') || '').match(/setFace\('([^']+)'\)/);
			var file = (links.last().attr('onclick') || '').match(/showDeletePopup\('([^']*)'\)/);
			if (!face || !file || file[1] !== '') {
				return;
			}
			links.last().remove();
			$(this).removeClass('ui-li-has-alt').addClass('live-face');
			show(this, face[1]);
		});
	}

	function watch() {
		var list = document.getElementById('face_files');
		if (!list || list.dataset.liveFaces) {
			return;
		}
		list.dataset.liveFaces = '1';
		code();	// Before the previews of the uploaded faces keep the clock busy
		new MutationObserver(decorateAll).observe(list, { childList: true });
		decorateAll();
	}

	window.LiveFaces = {
		load: load,
		mark: decorateAll,
		ready: function () { return code().catch(function () {}); }	// When the code is there, or can't be
	};
	$(document).on('pagecreate', watch);
	$(watch);
})();
