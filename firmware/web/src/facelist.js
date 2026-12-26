/*
 * The Clock Faces page's list and the settings above it. app.html builds the list (#face_files); this puts it in two
 * parts that open and close, the faces that were uploaded and the live ones, says how much room each takes, and shows
 * a few of the Clock page's settings.
 *
 * Each face also has a tick: whether it takes turns when the clock rotates its faces. The clock keeps those without one in
 * /ips/face_rotation.json, as { "<name>": false }, and POST /api/faces/rotation?name=&on= changes it.
 *
 * Sizes come from GET /face_sizes?set=faces: { "files": { "<name>": bytes }, "unpacked": { "<name>": bytes }, "memory": the
 * same }. Unpacked takes room in the file system as well, in memory doesn't. Without
 * it, on older firmware, there are none.
 */
(function () {
	if (window.FaceList) {
		return;	// Pages can be loaded twice
	}

	var PARTS = [
		{ id: 'mine', title: 'Your clock faces', live: false },
		{ id: 'live', title: 'Live faces, drawn by the clock', live: true }
	];
	var observer = null, sizes = null, timer = null;

	function currentFileSet() {
		return $('input[name=file_set]:checked').val() || 'faces';
	}

	// Which parts are closed is kept in the browser
	function isClosed(id) {
		try {
			return localStorage.getItem('faces_closed_' + id) === '1';
		} catch (e) {
			return false;
		}
	}
	function setClosed(id, closed) {
		try {
			localStorage.setItem('faces_closed_' + id, closed ? '1' : '0');
		} catch (e) {
		}
	}

	function nameOf(li) {
		var name = ($(li).find('a').first().attr('onclick') || '').match(/setFace\('([^']+)'\)/);
		return name ? name[1] : null;
	}

	// The name in an element of its own, with room for the size under it
	function decorate(li) {
		var $a = $(li).find('a').first();
		if ($a.find('.face-text').length) {
			return;
		}
		var name = nameOf(li);
		$a.contents().filter(function () { return this.nodeType === 3; }).remove();
		$a.prepend($('<span class="face-text">').append($('<span class="face-name">').text(name), $('<small class="face-size">')));
	}

	function kb(bytes) {
		return Math.ceil(bytes / 1024) + ' KB';
	}

	function showSizes() {
		$('#face_files > li').each(function () {
			var name = nameOf(this), text = '';
			if (!name) {
				return;
			}
			if ($(this).hasClass('live-face')) {
				text = 'Built in';
			} else if (sizes && sizes.set === currentFileSet() && sizes.files && sizes.files[name]) {
				text = kb(sizes.files[name]);
				if (sizes.unpacked && sizes.unpacked[name]) {
					text += ', and ' + kb(sizes.unpacked[name]) + ' unpacked';
				} else if (sizes.memory && sizes.memory[name]) {
					text += ', ready in memory';
				}
			}
			var $size = $(this).find('.face-size');
			if ($size.text() !== text) {
				$size.text(text);
			}
		});
	}

	// ---- Which take turns ----

	var left = {}, rotating = {};	// Left out: name -> false. And the Clock page's face_cycle and face_kind.
	var PERIODS = { 15: '15 minutes', 60: 'hour', 360: '6 hours', 1440: '24 hours' };

	function readRotation() {
		fetch('/ips/face_rotation.json', { cache: 'no-cache' }).then(function (r) { return r.ok ? r.json() : {}; }).then(function (json) {
			left = json || {};
			quietly(showRotation);
		}).catch(function () {});
	}

	function takesTurns(name) {
		return left[name] !== false;
	}

	function changeRotation(name) {
		var on = !takesTurns(name);
		function put(value) {
			if (value) {
				delete left[name];
			} else {
				left[name] = false;
			}
			quietly(showRotation);
		}
		put(on);	// Straight away, and back if the clock says no
		$('#file_error').text('');
		fetch('/api/faces/rotation?name=' + encodeURIComponent(name) + '&on=' + (on ? 1 : 0), { method: 'POST' }).then(function (r) {
			if (!r.ok) {
				throw new Error();
			}
		}).catch(function () {
			put(!on);
			$('#file_error').text('Could not save whether ' + name + ' is in the rotation.');
		});
	}

	function rotationButton(name) {
		return $('<span class="face-rotation" role="checkbox" tabindex="0">').text('In rotation')
			.attr('title', 'With a tick, this face takes its turn when the clock rotates its faces')
			.on('click keydown', function (e) {
				if (e.type === 'keydown' && e.key !== 'Enter' && e.key !== ' ') {
					return;
				}
				e.preventDefault();
				e.stopPropagation();	// Not the row's own click, which selects the face
				changeRotation(name);
			});
	}

	function showRotation() {
		var faces = currentFileSet() === 'faces', all = 0, on = 0, kind = Number(rotating.face_kind) || 0;
		$('#rotation_note').toggle(faces);
		$('#face_files > li').each(function () {
			var name = nameOf(this), $box = $(this).find('.face-rotation');
			if (!name) {
				return;
			}
			if (!faces) {
				$box.remove();
				return;
			}
			if (!$box.length) {
				$box = rotationButton(name).appendTo($(this).find('.face-text'));
			}
			$box.attr('aria-checked', String(takesTurns(name)));
			if (kind === 0 || (kind === 2) === $(this).hasClass('live-face')) {
				all++;
				on += takesTurns(name) ? 1 : 0;
			}
		});

		var minutes = Number(rotating.face_cycle), what = ['faces', 'pictures', 'live faces'][kind];
		$('#rotation_now').text(!('face_cycle' in rotating) ? '' : !minutes ? 'Rotating is off now.' :
			!on ? 'Rotating is on, but none of the ' + what + ' has a tick, so the face stays the same.' :
			'Rotating is on: another face every ' + (PERIODS[minutes] || minutes + ' minutes') + ', from ' + on + ' of ' + all + ' ' + what + '.');
	}

	// Asked for a moment after something changed, as more may. Not while the page still gets the live faces' code, which
	// is the largest thing on it.
	function readSizes() {
		clearTimeout(timer);
		timer = setTimeout(function () {
			(window.LiveFaces && window.LiveFaces.ready ? window.LiveFaces.ready() : Promise.resolve()).then(askSizes);
		}, 1000);
	}

	var asking = false, again = false;

	function askSizes() {
		if (asking) {
			again = true;
			return;
		}
		asking = true;
		var set = currentFileSet();
		fetch('/face_sizes?set=' + set, { cache: 'no-store' }).then(function (r) { return r.ok ? r.json() : null; }).then(function (json) {
			sizes = json;
			if (sizes) {
				sizes.set = set;
			}
			quietly(showSizes);
		}).catch(function () {}).then(function () {
			asking = false;
			if (again) {
				again = false;
				readSizes();
			}
		});
	}

	function apply(part) {
		var closed = isClosed(part.id);
		$('#face_part_' + part.id + ' button').attr('aria-expanded', String(!closed));
		$('#face_files > li').each(function () {
			if (nameOf(this) && $(this).hasClass('live-face') === part.live) {
				$(this).toggleClass('face-closed', closed);
			}
		});
	}

	// The faces with a divider above each part. Weather icons and slides have no parts.
	function arrange() {
		var $list = $('#face_files'), items = $list.children('li').filter(function () { return nameOf(this); }).get();
		items.forEach(decorate);
		$list.children('.face-part').remove();
		if (currentFileSet() !== 'faces' || !items.length) {
			return;
		}
		items.sort(function (a, b) { return nameOf(a).toLowerCase() < nameOf(b).toLowerCase() ? -1 : 1; });
		PARTS.forEach(function (part) {
			var mine = items.filter(function (li) { return $(li).hasClass('live-face') === part.live; });
			if (!mine.length) {
				return;
			}
			var $button = $('<button type="button" data-role="none">').append($('<span>').text(part.title), $('<small>').text(mine.length));
			$button.on('click', function () {
				setClosed(part.id, !isClosed(part.id));
				apply(part);
			});
			$list.append($('<li class="face-part">').attr('id', 'face_part_' + part.id).append($button), mine);
			apply(part);
		});
	}

	// What this changes in the list itself is no reason to do it again
	function quietly(change) {
		observer.disconnect();
		change();
		observer.observe(document.getElementById('face_files'), { childList: true });
	}

	function listChanged() {
		quietly(function () {
			if (window.LiveFaces && window.LiveFaces.mark) {
				window.LiveFaces.mark();	// Which are live says where they go
			}
			arrange();
			showSizes();
			showRotation();
		});
		readRotation();
		readSizes();
	}

	// ---- A few of the Clock page's settings ----

	var QUICK = ['time_or_date', 'hour_format', 'four_digit_display', 'date_format', 'face_effect'];

	function patch() {
		var original = window.updateElements;
		if (typeof original !== 'function' || original.quick) {
			return;
		}
		window.updateElements = function (values) {
			if (values && ('face_cycle' in values || 'face_kind' in values)) {
				['face_cycle', 'face_kind'].forEach(function (key) {
					if (key in values) {
						rotating[key] = values[key];
					}
				});
				if (observer && $('#rotation_note').length) {
					quietly(showRotation);
				}
			}
			// All of the Clock page's settings: only a few of them have something to show them here
			if (values && 'display_on' in values && $('#quick_settings').length && !$('#on_range').length) {
				var few = {};
				QUICK.forEach(function (key) {
					if (key in values) {
						few[key] = values[key];
					}
				});
				values = few;
			}
			return original.call(this, values);
		};
		window.updateElements.quick = true;
	}

	function askSettings() {
		if ($('#quick_settings').length && typeof getPageId === 'function' && getPageId('Clock')) {
			safeSend(getPageId('Clock') + ':');
		}
	}

	function watch() {
		var list = document.getElementById('face_files');
		if (!list || list.dataset.faceList) {
			return;
		}
		list.dataset.faceList = '1';
		patch();
		observer = new MutationObserver(listChanged);
		listChanged();
		// The clock says how much is free whenever its files changed: something was unpacked, or removed
		var free = document.getElementById('fs_free');
		if (free) {
			var showFree = function () {
				var bytes = parseInt(free.textContent.replace(/[^\d]/g, ''), 10);
				$('#fs_free_text').text(bytes >= 0 ? (bytes / 1048576).toFixed(1) + ' MB' : '...');
				readSizes();
			};
			new MutationObserver(showFree).observe(free, { childList: true, characterData: true, subtree: true });
			showFree();
		}
	}

	$(document).on('pagecreate', watch);
	$(document).on('pagecontainershow', function (event, ui) {
		if (ui.toPage && ui.toPage.find('#quick_settings').length) {
			setTimeout(askSettings, 400);	// After the page before it is gone, which may have the same settings
		}
	});
	$(watch);
	window.FaceList = { refresh: listChanged };
})();
