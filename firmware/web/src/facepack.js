/*
 * Opens an image set (.tar.gz or .tar.xz) in the browser, the way the clock does: unpack it, walk the tar, and hand each
 * BMP to the browser's own decoder. A browser can gunzip by itself, with DecompressionStream. It can't open an .xz: unxz() does,
 * for what the clock takes, see src/Unxz.h. Nothing here touches the clock's state; it only reads /ips/<set>/<file>, which
 * serveStatic() already exposes.
 *
 * window.FacePack.supported   false in browsers without DecompressionStream (then show no previews)
 * window.FacePack.load(url)   Promise of a Map: image name without .bmp -> { blob, width, height, bitDepth, bytes }
 *                             (with .live set to true if it's a live face)
 * window.FacePack.forget(url) drops a cached set, e.g. after it was uploaded again
 * window.FacePack.readTar(u8) the tar reader on its own
 * window.FacePack.unpack(blob) Promise of the tar in a .tar.gz or .tar.xz, as bytes
 */
window.FacePack = window.FacePack || (function () {
	var cache = {};	// url -> Promise

	function text(tar, from, len) {
		var s = '';
		for (var i = from; i < from + len && tar[i]; i++) {
			s += String.fromCharCode(tar[i]);
		}
		return s;
	}

	function describeBmp(bytes) {
		var ok = bytes.length > 30 && bytes[0] === 0x42 && bytes[1] === 0x4d;
		var v = new DataView(bytes.buffer, bytes.byteOffset, bytes.byteLength);
		return {
			// The clock serves files as text/plain; a typed Blob is what an <img> needs
			blob: new Blob([bytes], { type: 'image/bmp' }),
			width: ok ? v.getInt32(18, true) : 0,
			height: ok ? Math.abs(v.getInt32(22, true)) : 0,
			bitDepth: ok ? v.getUint16(28, true) : 0,
			bytes: bytes.length
		};
	}

	function readTar(tar) {
		var images = new Map();
		for (var pos = 0; pos + 512 <= tar.length;) {
			var name = text(tar, pos, 100);
			if (!name) {
				break;	// The two empty blocks that end the archive
			}
			var size = parseInt(text(tar, pos + 124, 12).trim() || '0', 8);
			var type = String.fromCharCode(tar[pos + 156] || 48);
			var prefix = text(tar, pos + 257, 6) === 'ustar' ? text(tar, pos + 345, 155) : '';
			var full = (prefix ? prefix + '/' : '') + name;
			var data = tar.subarray(pos + 512, pos + 512 + size);
			pos += 512 + Math.ceil(size / 512) * 512;

			if (/(^|\/)live\.txt$/.test(full)) {
				images.live = true;	// The clock draws this face itself: the images are stills
			}
			// Regular files only. The clock keeps just the file name, so do the same with "./" and folders.
			if ((type === '0' || type === '\0') && /\.bmp$/i.test(full)) {
				var base = full.split('/').pop();
				if (base.indexOf('._') !== 0) {	// macOS resource forks
					images.set(base.replace(/\.bmp$/i, ''), describeBmp(data));
				}
			}
		}
		return images;
	}

	// ---- .xz: one block of LZMA2, with lc + lp of at most 4 ----

	function unxz(file) {
		var at = 0, out = null, done = 0;

		function broken() {
			return new Error('Not a .xz that the clock can read');
		}
		function byte() {
			if (at >= file.length) {
				throw broken();
			}
			return file[at++];
		}
		function two() {
			return byte() << 8 | byte();
		}

		// How large it is unpacked is in the index, before the last 12 bytes
		var end = file.length - 12;
		if (end < 24 || file[end + 10] !== 0x59 || file[end + 11] !== 0x5a || file[0] !== 0xfd || file[1] !== 0x37) {
			throw broken();
		}
		at = end - ((file[end + 4] | file[end + 5] << 8 | file[end + 6] << 16) + 1) * 4;
		if (at < 12 || byte() !== 0 || byte() !== 1) {
			throw broken();
		}
		function varied() {
			for (var n = 0, shift = 0, b; ; shift += 7) {
				b = byte();
				n |= (b & 127) << shift;
				if (!(b & 128)) {
					return n;
				}
			}
		}
		varied();
		var size = varied();
		if (size > 1 << 24) {
			throw broken();
		}
		out = new Uint8Array(size);
		at = 12;
		at += (file[at] + 1) * 4;	// The block's header

		var lc = 0, lp = 0, pb = 0, state = 0, reps = [0, 0, 0, 0], range = 0, code = 0, stop = 0, p = null;

		function fresh(n) {
			return new Uint16Array(n).fill(1024);
		}
		function reset() {
			var lengths = function () { return { choice: fresh(2), low: fresh(128), mid: fresh(128), high: fresh(256) }; };
			p = { match: fresh(192), rep: fresh(12), rep0: fresh(12), rep1: fresh(12), rep2: fresh(12), rep0Long: fresh(192), slot: fresh(256),
				special: fresh(128), align: fresh(16), length: lengths(), repLength: lengths(), literal: fresh(0x300 << 4) };
			state = 0;
			reps = [0, 0, 0, 0];
		}
		function normalize() {
			if (range < 0x1000000) {
				range = range * 256;
				code = code * 256 + byte();
			}
		}
		function bit(from, i) {
			normalize();
			var bound = Math.floor(range / 2048) * from[i];
			if (code < bound) {
				range = bound;
				from[i] += (2048 - from[i]) >> 5;
				return 0;
			}
			range -= bound;
			code -= bound;
			from[i] -= from[i] >> 5;
			return 1;
		}
		function tree(from, start, bits) {
			var n = 1;
			for (var i = 0; i < bits; i++) {
				n = n << 1 | bit(from, start + n);
			}
			return n - (1 << bits);
		}
		function treeBack(from, start, bits) {
			var n = 1, value = 0;
			for (var i = 0; i < bits; i++) {
				var b = bit(from, start + n);
				n = n << 1 | b;
				value |= b << i;
			}
			return value;
		}
		function direct(bits) {
			for (var value = 0; bits > 0; bits--) {
				normalize();
				range = Math.floor(range / 2);
				var b = code >= range ? 1 : 0;
				code -= b * range;
				value = value * 2 + b;
			}
			return value;
		}
		function length(from, place) {
			return !bit(from.choice, 0) ? 2 + tree(from.low, place * 8, 3) : !bit(from.choice, 1) ? 10 + tree(from.mid, place * 8, 3) : 18 + tree(from.high, 0, 8);
		}

		function lzma() {
			while (done < stop) {
				var place = done & ((1 << pb) - 1), much, n;
				if (!bit(p.match, state * 16 + place)) {
					var before = done > 0 ? out[done - 1] : 0, start = 0x300 * (((done & ((1 << lp) - 1)) << lc) + (before >> (8 - lc)));
					n = 1;
					if (state >= 7) {
						var other = out[done - reps[0] - 1];
						do {
							var b = other >> 7 & 1, got = bit(p.literal, start + ((1 + b) << 8) + n);
							other <<= 1;
							n = n << 1 | got;
						} while (got === b && n < 0x100);
					}
					while (n < 0x100) {
						n = n << 1 | bit(p.literal, start + n);
					}
					out[done++] = n;
					state = state < 4 ? 0 : state < 10 ? state - 3 : state - 6;
					continue;
				}
				if (!bit(p.rep, state)) {
					much = length(p.length, place);
					state = state < 7 ? 7 : 10;
					var slot = tree(p.slot, Math.min(much - 2, 3) * 64, 6), distance = slot;
					if (slot >= 4) {
						var bits = (slot >> 1) - 1, base = (2 | (slot & 1)) * Math.pow(2, bits);
						distance = slot < 14 ? base + treeBack(p.special, base - slot, bits) : base + direct(bits - 4) * 16 + treeBack(p.align, 0, 4);
					}
					reps = [distance, reps[0], reps[1], reps[2]];
				} else {
					if (!bit(p.rep0, state)) {
						if (!bit(p.rep0Long, state * 16 + place)) {
							out[done] = out[done - reps[0] - 1];
							done++;
							state = state < 7 ? 9 : 11;
							continue;
						}
					} else {
						var which = !bit(p.rep1, state) ? 1 : !bit(p.rep2, state) ? 2 : 3;
						reps.unshift(reps.splice(which, 1)[0]);
					}
					much = length(p.repLength, place);
					state = state < 7 ? 8 : 11;
				}
				if (reps[0] >= done || much > stop - done) {
					throw broken();
				}
				for (n = done - reps[0] - 1; much > 0; much--) {
					out[done++] = out[n++];
				}
			}
			normalize();
		}

		for (var control; (control = byte()) !== 0;) {
			if (control >= 0x80) {
				stop = done + (((control & 0x1f) << 16) + two() + 1);
				two();
				var anew = control >> 5 & 3;
				if (anew >= 2) {
					var value = byte();
					lc = value % 9;
					lp = Math.floor(value / 9) % 5;
					pb = Math.floor(value / 45);
				}
				if (anew >= 1) {
					reset();
				}
				if (!p || stop > size || lc + lp > 4) {
					throw broken();
				}
				byte();
				code = two() * 65536 + two();
				range = 0xffffffff;
				lzma();
			} else if (control <= 2) {
				for (var left = two() + 1; left > 0; left--) {
					out[done++] = byte();
				}
			} else {
				throw broken();
			}
		}
		if (done !== size) {
			throw broken();
		}
		return out;
	}

	function unpack(blob) {
		return blob.slice(0, 2).arrayBuffer().then(function (start) {
			if (new Uint8Array(start)[0] === 0xfd) {
				return blob.arrayBuffer().then(function (buffer) { return unxz(new Uint8Array(buffer)); });
			}
			return new Response(blob.stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer().then(function (buffer) { return new Uint8Array(buffer); });
		});
	}

	function fetchSet(url) {
		return fetch(url, { cache: 'no-cache' }).then(function (res) {
			if (!res.ok) {
				var err = new Error(url + ': HTTP ' + res.status);
				err.status = res.status;
				throw err;
			}
			return res.blob();
		}).then(unpack).then(readTar);
	}

	return {
		supported: typeof DecompressionStream !== 'undefined' && typeof Map !== 'undefined',
		load: function (url) {
			if (!cache[url]) {
				cache[url] = fetchSet(url);
				cache[url].catch(function () {
					delete cache[url];	// So it's tried again next time
				});
			}
			return cache[url];
		},
		forget: function (url) {
			delete cache[url];
		},
		readTar: readTar,
		unpack: unpack
	};
})();
