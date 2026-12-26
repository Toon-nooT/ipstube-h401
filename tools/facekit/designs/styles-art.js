/*
 * Art movements, crafts and typography. Each face is after a way of working, not after a work: compositions,
 * lettering and ornaments are made up here.
 */
'use strict';

const INK = '#16130f';

addFaces({
    // ---- Art movements ----
    de_stijl(c, n, r) {
        fillAll(c, '#f6f3ea');
        const s = style({ set: 'a', w: 25, ends: 'flat', square: true }), xs = [0, 30, 62, 104, W], ys = [0, 38, 92, 150, 204, H];
        for (let i = 0; i < 4; i++) for (let j = 0; j < 5; j++) if (r() < 0.42) rect(c, xs[i], ys[j], xs[i + 1] - xs[i], ys[j + 1] - ys[j], pick(r, ['#d8281e', '#f4c81c', '#1c3f9c', '#dcd8cc']));
        for (const x of xs) rect(c, x - 2.5, 0, 5, H, INK); for (const y of ys) rect(c, 0, y - 2.5, W, 5, INK);
        type(c, n, s, INK, 5); type(c, n, s, '#fffdf4');
    },
    bauhaus(c, n) {
        fillAll(c, '#efe6d2'); const k = num(n);
        disc(c, 98, 62, 48, '#d63a24'); poly(c, [[0, H], [0, 128], [92, H]], '#1f4e9e'); rect(c, 0, 0, 40, 96, '#efb71e');
        for (let i = 0; i < 5; i++) rect(c, 100, 176 + i * 11, 35, 5, INK); c.save(); c.translate(CX, CY); c.rotate(k * 0.35); rect(c, -90, 58, 180, 4, INK); c.restore();
        type(c, n, style({ set: 'g', w: 22, ends: 'flat', box: [34, 36, 67, 168] }), INK);
    },
    cubism(c, n, r) {
        const s = style({ set: 'a', w: 28 }), cold = ['#6d6a5c', '#8c8468', '#4c5250', '#a39a7c', '#3c3a34'], warm = ['#e8b45a', '#d98a3c', '#f2d49a', '#c8682c'];
        for (const inner of [0, 1]) {
            const paint = (q) => { for (let i = 0; i < 70; i++) { const x = r() * W, y = r() * H, a = r() * 6, l = 24 + r() * 40, col = pick(r, inner ? warm : cold); poly(q, [[x, y], [x + Math.cos(a) * l, y + Math.sin(a) * l], [x + Math.cos(a + 0.9) * l * 0.8, y + Math.sin(a + 0.9) * l * 0.8]], slant(q, x, y, x + Math.cos(a) * l, y + Math.sin(a) * l, col, mix(col, '#1a1814', 0.5))); line(q, [[x, y], [x + Math.cos(a) * l, y + Math.sin(a) * l]], 'rgba(20,18,14,0.55)', 1); } };
            if (inner) { type(c, n, s, '#1a1814', 3); inside(c, n, s, (q) => { fillAll(q, '#dca050'); paint(q); }); } else { fillAll(c, '#6d6a5c'); paint(c); }
        }
    },
    pointillism(c, n, r) {
        fillAll(c, '#20304a'); const hit = hitTest(n, style({ w: 27 }));
        for (let i = 0; i < 5200; i++) {
            const x = r() * W, y = r() * H, sky = y < 150;
            const col = hit(x, y) ? pick(r, ['#ffb02a', '#ff7a1e', '#ffe07a', '#f04a3a', '#fff0b0']) : sky ? pick(r, ['#3a6ac8', '#5a94e0', '#2a4a9c', '#7a6ac8', '#8ac0ec']) : pick(r, ['#2a7a4a', '#4a9a4a', '#1c5a52', '#3a6a9a', '#8ab04a']);
            disc(c, x, y, 1 + r() * 1.1, col);
        }
    },
    water_garden(c, n, r) {
        fillAll(c, '#2c5a6a'); const dab = (q, x, y, l, col) => line(q, [[x, y], [x + l, y + (r() - 0.5) * 4]], col, 2.5 + r() * 3);
        for (let i = 0; i < 620; i++) { const y = r() * H; dab(c, r() * W - 8, y, 8 + r() * 14, pick(r, ['#3a7a84', '#5a9a8a', '#7a8ac0', '#2a4a7a', '#9ab8c8', '#4a8a5a'])); }
        for (let i = 0; i < 11; i++) { const x = r() * W, y = 14 + i * 21; oval(c, x, y, 15, 5, '#5a9a4a'); for (let j = 0; j < 7; j++) dab(c, x - 6 + r() * 8, y - 3 + r() * 3, 4, pick(r, ['#f4b8d0', '#ffffff', '#e87aa8'])); }
        const s = style({ w: 21 }); c.globalAlpha = 0.8; type(c, n, s, '#1c3a56', 4); c.globalAlpha = 1;
        inside(c, n, s, (q) => { fillAll(q, '#f2c8b0'); for (let i = 0; i < 520; i++) dab(q, r() * W - 6, r() * H, 5 + r() * 9, pick(r, ['#ffe8c0', '#ffc8a0', '#ffd8e0', '#fff8e8', '#f0a8a0'])); });
    },
    swirling_night(c, n, r) {
        fillAll(c, '#0c1f56'); const s = style({ w: 17 }), hit = hitTest(n, s, 5), eyes = [[104, 38, 1], [22, 92, 0.8], [112, 150, 0.9], [26, 206, 0.8]];
        for (let i = 0; i < 1500; i++) {
            let x = r() * W, y = r() * H; const p = [[x, y]], col = pick(r, ['#1d49a8', '#3a78d0', '#7ab0e4', '#16307a', '#c8d8a0']);
            for (let k = 0; k < 5; k++) { let vx = 0.7, vy = 0.2 * Math.sin(x / 18); for (const [ex, ey, m] of eyes) { const dx = x - ex, dy = y - ey, d = Math.hypot(dx, dy) + 4; vx += -dy / d * 34 * m / d; vy += dx / d * 34 * m / d; } const l = Math.hypot(vx, vy); x += vx / l * 3; y += vy / l * 3; p.push([x, y]); }
            if (!hit(p[2][0], p[2][1])) line(c, p, col, 1.7);
        }
        for (const [x, y, m] of eyes) for (let q = 5; q > 0; q--) ring(c, x, y, q * 2.4 * m, q % 2 ? '#ffd84a' : '#fff2b0', 1.8);
        type(c, n, s, '#081238', 3); inside(c, n, s, (q) => { fillAll(q, '#f0a81c'); for (let i = 0; i < 420; i++) { const x = r() * W, y = r() * H; line(q, [[x, y], [x + 6, y - 5]], pick(r, ['#ffe070', '#ffc030', '#fff4c0', '#e07a10']), 2); } });
    },
    fauvism(c, n, r) {
        fillAll(c, '#ff8a5a'); const wob = (y, a, col) => { const p = [[0, H]]; for (let x = 0; x <= W; x += 9) p.push([x, y + Math.sin(x / 17 + y) * a + (r() - 0.5) * 6]); p.push([W, H]); poly(c, p, col); };
        rect(c, 0, 0, W, 90, '#ffd23a'); wob(62, 12, '#e8407a'); wob(104, 9, '#2a9a8a'); wob(148, 10, '#3a5ac8'); wob(190, 8, '#e84a2a');
        for (let i = 0; i < 90; i++) { const x = r() * W, y = r() * H; line(c, [[x, y], [x + 11, y + 4]], pick(r, ['#ffe07a', '#38c0a0', '#ff5a8a', '#5a4ac0']), 4); }
        const s = style({ w: 20, warp: (x, y, p) => [x + Math.sin(p.s / 14) * 2, y + Math.cos(p.s / 11) * 2] }); type(c, n, s, '#14305a', 6); type(c, n, s, '#8af06a'); type(c, n, { ...s, w: 6 }, '#f8ffd0', 0, -4, -3);
    },
    woodcut(c, n, r) {
        fillAll(c, '#ece2c8'); const s = style({ set: 'a', w: 26, ends: 'flat', square: true, warp: (x, y) => [x + (y - CY) * -0.06 + Math.sin(y / 9) * 1.5, y] });
        for (let i = 0; i < 46; i++) { const a = i / 46 * TAU; const p = []; for (let d = 8; d < 170; d += 9) p.push([CX + Math.cos(a) * d + (r() - 0.5) * 3, 88 + Math.sin(a) * d + (r() - 0.5) * 3]); line(c, p, INK, 2 + r() * 4); }
        type(c, n, s, '#ece2c8', 7); inside(c, n, s, (q) => { fillAll(q, '#a8201a'); for (let i = 0; i < 90; i++) { const x = r() * W, y = r() * H; line(q, [[x, y], [x + 12 + r() * 14, y + 5]], '#ece2c8', 0.8); } }); frame(c, 3, 3, W - 6, H - 6, INK, 6);
    },
    art_nouveau(c, n) {
        fillAll(c, vertical(c, 0, H, '#f0dfae', '#cfc48c', '#8fa678')); const g1 = '#5a6a3a', gold = '#a87a24';
        for (const m of [-1, 1]) { c.save(); c.translate(CX, 0); c.scale(m, 1); for (let i = 0; i < 4; i++) { c.strokeStyle = i % 2 ? gold : g1; c.lineWidth = 3.4 - i * 0.6; c.beginPath(); c.moveTo(4 + i * 3, H); c.bezierCurveTo(110 - i * 10, 210, 20 + i * 12, 120, 62 - i * 6, 62); c.bezierCurveTo(74 - i * 5, 26, 34, 10 + i * 5, 26 + i * 4, 32 + i * 2); c.stroke(); } leaf(c, 50, 150, 24, -1.2, g1, '#c8c88a'); leaf(c, 44, 96, 20, -2.2, '#7a8a4a', '#c8c88a'); blossom(c, 30, 30, 14, '#d86a4a', '#ffe08a', 6); c.restore(); }
        type(c, n, style({ box: [42, 60, 51, 142], w: (p) => 7 + 10 * p.v, ball: 8, warp: (x, y, p, g) => [x, g[2] + g[4] * Math.pow((y - g[2]) / g[4], 1.35)] }), '#3a2414');
    },
    op_art(c, n) {
        fillAll(c, '#fff'); const s = style({ w: 31 }), hit = hitTest(n, s), rim = hitTest(n, s, 2.5), d = c.getImageData(0, 0, W, H);
        for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const h = hit(x, y), v = h ? Math.sin((x + Math.sin(y / 14) * 3) * 1.05) : rim(x, y) ? -1 : Math.sin((y + Math.sin(x / 19) * 8) * 0.5), k = Math.max(0, Math.min(255, 128 + v * 420)), o = (y * W + x) * 4; d.data[o] = d.data[o + 1] = d.data[o + 2] = k; } c.putImageData(d, 0, 0);
    },
    op_bulge(c, n) {
        const hit = hitTest(n, style({ w: 24, box: [36, 38, 63, 164] })), d = c.getImageData(0, 0, W, H);
        for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const dx = (x - CX) / 82, dy = (y - CY) / 122, q = Math.min(1, Math.hypot(dx, dy)), z = Math.asin(q) / (q || 1) * 0.64, u = dx * z * 7, v = dy * z * 11, on = (Math.floor(u + 50) + Math.floor(v + 50)) % 2, h = hit(x, y), o = (y * W + x) * 4, sh = 1.05 - q * 0.6, col = h ? (on ? [255, 60, 90] : [255, 214, 60]) : on ? [20, 30, 90] : [240, 244, 255]; for (let k = 0; k < 3; k++) d.data[o + k] = col[k] * sh; } c.putImageData(d, 0, 0);
    },
    pop_panels(c, n) {
        const cs = [['#ff3f8e', '#ffe600'], ['#00b8d8', '#ff5a1e'], ['#ffd400', '#6a2ad8'], ['#6ae04a', '#ff2a6a']], s = style({ w: 22 });
        cs.forEach(([bg, fg], i) => { c.save(); c.beginPath(); c.rect((i % 2) * CX, (i >> 1) * CY, CX, CY); c.clip(); c.translate((i % 2) * CX, (i >> 1) * CY); c.scale(0.5, 0.5); fillAll(c, bg); type(c, n, s, INK, 3, 7, 6); type(c, n, s, fg); type(c, n, { ...s, w: 4 }, '#fff', 0, -5, -4); c.restore(); });
    },
    suprematism(c, n, r) {
        fillAll(c, '#f1ede2'); const bar = (x, y, w, h, a, col) => { c.save(); c.translate(x, y); c.rotate(a); rect(c, -w / 2, -h / 2, w, h, col); c.restore(); }, k = num(n);
        bar(30, 44, 54, 54, 0.3, '#16161a'); bar(104, 70, 74, 13, -0.6, '#d42a1e'); bar(24, 188, 80, 9, 0.5, '#e8b41c'); bar(108, 196, 38, 38, k * 0.3, '#1f4aa0'); bar(92, 24, 40, 5, 0.3, '#16161a'); bar(18, 130, 34, 5, -0.8, '#2a7a4a'); disc(c, 116, 128, 11, '#16161a');
        type(c, n, style({ set: 'a', w: 21, ends: 'flat', square: true, box: [38, 46, 60, 148], warp: (x, y) => [x + (CY - y) * 0.2, y + (x - CX) * 0.12] }), '#d42a1e'); void r;
    },
    constructivism(c, n) {
        fillAll(c, '#ece0c4'); poly(c, [[0, 0], [W, 0], [W, 58], [0, 128]], '#c8241a'); poly(c, [[0, H], [0, 206], [W, 142], [W, 168]], INK); ring(c, 104, 190, 30, INK, 7); ring(c, 104, 190, 18, '#c8241a', 4);
        for (let i = 0; i < 6; i++) line(c, [[-5, 150 + i * 7], [60, 119 + i * 7]], INK, 1.6);
        const s = style({ set: 'a', w: 25, ends: 'flat', square: true, box: [36, 46, 62, 148], warp: (x, y) => [x, y - (x - CX) * 0.46] }); extrude(c, n, s, INK, 7, -1, 1); type(c, n, s, '#fff8e4');
    },
    futurism(c, n) {
        fillAll(c, '#141a2e'); const s = style({ w: 17, box: [48, 36, 62, 168], warp: (x, y) => [x + (CY - y) * 0.22, y] });
        for (let i = 13; i >= 0; i--) { c.globalAlpha = 0.16 + 0.05 * (13 - i); type(c, n, s, mix('#e8641e', '#2a7ac8', i / 13), i ? 0 : 1, -i * 5, i * 1.6); } c.globalAlpha = 1;
        for (let i = 0; i < 12; i++) line(c, [[-5, 24 + i * 19], [60 + (i * 37) % 70, 14 + i * 17]], 'rgba(255,220,150,0.3)', 1.2); type(c, n, s, '#ffe8b0');
    },
    surreal_melt(c, n, r) {
        fillAll(c, vertical(c, 0, 150, '#3a78b0', '#f2d9a0')); rect(c, 0, 138, W, 102, vertical(c, 138, H, '#d8a45a', '#8a5a2a')); poly(c, [[84, 138], [108, 118], [135, 128], [135, 138]], '#a87a5a'); poly(c, [[0, 176], [88, 176], [106, 196], [0, 196]], '#6a4424'); rect(c, 0, 196, 106, 44, '#4a2e18');
        const s = style({ w: 18, box: [30, 22, 62, 152], warp: (x, y, p) => [x + Math.sin(y / 24) * 4, y + Math.max(0, y - 120) * 0.12 + (p.v > 0.85 ? Math.sin(x / 7) * 5 : 0)] }); type(c, n, s, 'rgba(50,26,8,0.5)', 0, 7, 5); type(c, n, s, vertical(c, 20, 190, '#fff2c8', '#e0a838')); type(c, n, { ...s, w: 4 }, '#fffbe8', 0, -4, -3);
        for (const L of layout(n, s.box).flatMap((g) => lines(g, s))) for (let i = 9; i < L.length; i += 16) if (L[i].v > 0.8 && r() < 0.8) { const l = 14 + r() * 30; line(c, [[L[i].x, L[i].y], [L[i].x, L[i].y + l]], '#e0a838', 7); disc(c, L[i].x, L[i].y + l, 4.6, '#eec060'); }
    },
    surreal_sky(c, n) {
        const sky = (q) => { fillAll(q, vertical(q, 0, H, '#2f7ed0', '#a8d8f6')); blurred(q, 2, () => { for (const [x, y] of [[24, 40], [92, 74], [40, 118], [104, 160], [30, 204], [80, 22]]) for (let i = 0; i < 5; i++) disc(q, x - 16 + i * 8, y + (i % 2 ? -5 : 2), 9 - Math.abs(i - 2) * 1.6, '#fff'); }); };
        rect(c, 0, 0, W, 196, '#7c1f2a'); for (let x = 9; x < W; x += 18) rect(c, x, 0, 7, 196, '#8c2a34'); rect(c, 0, 196, W, 44, vertical(c, 196, H, '#7a4a26', '#3a2010')); rect(c, 0, 190, W, 7, '#e8dcc8');
        const s = style({ w: 28, box: [34, 32, 67, 160] }); type(c, n, s, '#2a080c', 0, 5, 5); type(c, n, s, '#f4ead8', 3); inside(c, n, s, sky);
    },
    action_painting(c, n, r) {
        fillAll(c, '#e6dfcf'); const fling = (col, m) => { for (let i = 0; i < m; i++) { let x = r() * W, y = r() * H, a = r() * 6; const p = []; for (let k = 0; k < 26; k++) { p.push([x, y]); a += (r() - 0.5) * 1.1; x += Math.cos(a) * 7; y += Math.sin(a) * 7; } line(c, p, col, 0.8 + r() * 2); for (let k = 0; k < 6; k++) disc(c, r() * W, r() * H, r() * 3, col); } };
        for (const col of ['#8a8070', '#b89a5a', '#4a5a66']) fling(col, 8); const s = style({ w: 21, warp: (x, y, p) => [x + Math.sin(p.s / 5) * 1.6, y + Math.cos(p.s / 7) * 1.6] }); type(c, n, s, INK); fling('#e6dfcf', 3); fling('#c8341e', 2); fling(INK, 2);
    },
    colour_field(c, n) {
        fillAll(c, '#5a1420'); blurred(c, 6, () => { rect(c, 12, 14, 111, 92, '#e8582a'); rect(c, 12, 116, 111, 38, '#f2b03a'); rect(c, 12, 164, 111, 64, '#a01c34'); }); const s = style({ set: 'g', w: 15, box: [42, 48, 51, 144] }); blurred(c, 3, () => type(c, n, s, '#ffeccf')); c.globalAlpha = 0.65; type(c, n, s, '#fff6e6'); c.globalAlpha = 1;
    },
    one_line(c, n) {
        fillAll(c, '#faf7f0'); const s = style({ w: 3.4, warp: (x, y, p) => [x + Math.sin(p.s / 19) * 2.4, y + Math.sin(p.s / 15 + 1) * 2.4] });
        const g = layout(n, s.box); for (const q of g) for (const L of lines(q, s)) { if (L.closed) continue; const a = L[0], b = L[L.length - 1]; for (const [p, d] of [[a, -1], [b, 1]]) { c.strokeStyle = INK; c.lineWidth = 3.4; c.lineCap = 'round'; c.beginPath(); c.moveTo(p.x, p.y); c.bezierCurveTo(p.x + Math.cos(p.a) * d * 22, p.y + Math.sin(p.a) * d * 22, d < 0 ? 0 : W, p.y + d * 30, d < 0 ? -9 : W + 9, p.y + d * 4); c.stroke(); } }
        type(c, n, s, INK); disc(c, 108, 28, 9, '#e8604a');
    },
    maze_doodle(c, n, r) {
        const s = style({ w: 30 }), hit = hitTest(n, s), q = 7.5; const walls = (col) => { for (let y = 0; y < H; y += q) for (let x = 0; x < W; x += q) line(c, r() < 0.5 ? [[x, y], [x + q, y + q]] : [[x + q, y], [x, y + q]], col(x + q / 2, y + q / 2), 2.6); };
        fillAll(c, '#101018'); type(c, n, s, '#ffe14a'); walls((x, y) => (hit(x, y) ? '#101018' : '#3a56d8'));
    },
    paper_cutouts(c, n, r) {
        [['#1f5fc0', 0, 0], ['#f2a81c', CX, 0], ['#e4572e', 0, CY], ['#2f9a5a', CX, CY]].forEach(([col, x, y]) => rect(c, x, y, CX + 1, CY + 1, col));
        const weed = (x, y, k, col, t) => { c.save(); c.translate(x, y); c.rotate(t); c.scale(k, k); for (const m of [-1, 1]) for (let i = 0; i < 4; i++) oval(c, m * (9 - i), -i * 10, 11 - i * 1.6, 4.4, col, m * -0.6); oval(c, 0, -18, 4, 25, col); c.restore(); };
        for (const [x, y, k, col, t] of [[24, 58, 1, '#fff6e0', 0.2], [112, 60, 0.9, '#c8285a', -0.3], [20, 220, 0.9, '#14284a', 0.3], [116, 222, 1, '#fff6e0', -0.2]]) weed(x, y, k, col, t);
        const s = style({ w: 25, warp: (x, y, p) => [x + Math.sin(p.s / 13) * 2, y + Math.sin(p.s / 17) * 2] }); type(c, n, s, 'rgba(0,0,0,0.25)', 1, 3, 3); type(c, n, s, INK); void r;
    },
    gold_mosaic(c, n, r) {
        fillAll(c, '#2a1c0a'); const hit = hitTest(n, style({ w: 25 })), hit2 = hitTest(n, style({ w: 25 }), 6);
        for (let y = 0; y < H; y += 6.6) for (let x = (y / 6.6 % 2) * 3; x < W; x += 6.6) { const h = hit(x + 3, y + 3), e = hit2(x + 3, y + 3), col = h ? pick(r, ['#1f3f9a', '#2a5ac0', '#16307a', '#3a78d8']) : e ? pick(r, ['#8a1a1e', '#a82a28']) : pick(r, ['#e0b040', '#f2cc60', '#c89428', '#ffe08a', '#b8821e']); c.save(); c.translate(x + 3, y + 3); c.rotate((r() - 0.5) * 0.3); rect(c, -2.8, -2.8, 5.6, 5.6, col); rect(c, -2.8, -2.8, 5.6, 1.2, 'rgba(255,255,255,0.3)'); c.restore(); }
    },
    pompeii_fresco(c, n, r) {
        fillAll(c, '#a8321e'); rect(c, 0, 200, W, 40, '#2a1814'); frame(c, 10, 10, W - 20, 182, '#e8c878', 3); frame(c, 15, 15, W - 30, 172, '#5a1c10', 1.5); for (const x of [10, W - 10]) for (let y = 24; y < 190; y += 13) leaf(c, x, y, 9, x < 50 ? 0.5 : 2.6, '#6a8a4a');
        for (let x = 6; x < W; x += 18) { ring(c, x + 4, 220, 6, '#e8c878', 1.6); disc(c, x + 4, 220, 2, '#e8c878'); }
        type(c, n, style({ box: [42, 36, 51, 130], w: contrast(16, 7), serif: [27, 5], ball: 6 }), '#f2e2b8'); for (let i = 0; i < 9; i++) { let x = r() * W, y = r() * H; const p = []; for (let k = 0; k < 7; k++) { p.push([x, y]); x += (r() - 0.5) * 20; y += r() * 13; } line(c, p, 'rgba(30,10,5,0.55)', 1); } grain(c, r, 500, 'rgba(40,10,5,0.2)', 'rgba(255,230,190,0.16)', 1.8);
    },
    illuminated_initial(c, n, r) {
        paper(c, r, '#ecdcb0'); rect(c, 10, 12, 115, 190, '#1f3f8c'); frame(c, 10, 12, 115, 190, '#d8a42a', 6); frame(c, 15, 17, 105, 180, '#7a1c1c', 2);
        for (const m of [-1, 1]) for (let i = 0; i < 6; i++) { c.strokeStyle = '#4aa05a'; c.lineWidth = 2; c.beginPath(); const y = 34 + i * 28; c.arc(CX + m * 41, y, 8, 0, 5); c.stroke(); disc(c, CX + m * 41, y, 3, i % 2 ? '#e84a3a' : '#f0c040'); }
        const s = style({ set: 'a', pen: [-0.75, 11, 2], box: [42, 40, 51, 132] }); type(c, n, s, '#5a3a08', 2); type(c, n, s, slant(c, 30, 30, 110, 180, '#fff2a8', '#d8a02a', '#ffe68a', '#b87c14')); for (let i = 0; i < 3; i++) for (let x = 12; x < 120; x += 4 + r() * 5) line(c, [[x, 213 + i * 9], [x + 2, 218 + i * 9]], '#4a3018', 1.6);
    },
    ukiyo_wave(c, n) {
        fillAll(c, vertical(c, 0, 170, '#e8d8b0', '#f4ecd4')); disc(c, 100, 44, 20, '#d0402a'); const s = style({ w: 17, box: [34, 26, 67, 130] }); type(c, n, s, '#f4ecd4', 4); type(c, n, s, '#1b2f58');
        const wave = (y, col, foam, ph) => { const p = [[-4, H]]; for (let x = -4; x <= W + 4; x += 2) { const t = ((x + ph) % 46 + 46) % 46 / 46; p.push([x, y - 26 * Math.pow(t, 2.4) * (t < 0.93 ? 1 : 0.4)]); } p.push([W + 4, H]); poly(c, p, col); for (let i = 1; i < p.length - 1; i += 2) disc(c, p[i][0], p[i][1], 2.6 + (i % 3) * 0.7, foam); for (let k = 1; k < 4; k++) line(c, p.slice(1, -1).map(([a, b]) => [a, b + k * 8]), 'rgba(255,255,255,0.35)', 1); };
        wave(176, '#4a7ab0', '#f8f4e6', 0); wave(203, '#2a5590', '#f8f4e6', 20); wave(228, '#17386c', '#f8f4e6', 7);
    },
    rose_window(c, n) {
        fillAll(c, '#0a0a10'); const cs = ['#c8202e', '#1f4ac0', '#e0a41c', '#1a8a5a', '#7a2ab0'];
        for (let q = 4; q > 0; q--) for (let i = 0; i < 12; i++) { const a = i * TAU / 12 + q * 0.26, d = q * 25; glow(c, cs[(i + q) % 5], 5, () => oval(c, CX + Math.cos(a) * d, CY + Math.sin(a) * d * 1.02, 11.5, 7 + q, cs[(i + q) % 5], a)); }
        for (const q of [42, 66, 92, 118]) ring(c, CX, CY, q, '#2c2a34', 3); const s = style({ box: [44, 64, 47, 112], w: contrast(15, 8), serif: [24, 5] }); type(c, n, s, '#0a0a10', 8); glow(c, '#ffd86a', 8, () => type(c, n, s, '#ffe9a8'));
    },
    gilded_frame(c, n) {
        fillAll(c, '#160e0a'); const gold = slant(c, 0, 0, W, H, '#fff0a8', '#b8801c', '#f6d870', '#8a5a10', '#ffe898'); frame(c, 11, 11, W - 22, H - 22, gold, 20); frame(c, 22, 22, W - 44, H - 44, '#4a2c08', 2); frame(c, 2, 2, W - 4, H - 4, '#5a380c', 3);
        const curl = (x, y, a) => { c.save(); c.translate(x, y); c.rotate(a); for (const m of [-1, 1]) { c.strokeStyle = '#6a430c'; c.lineWidth = 3; c.beginPath(); c.arc(m * 9, 0, 6, 0, 4.4); c.stroke(); } disc(c, 0, 0, 4.5, '#fff0a8'); c.restore(); };
        for (const y of [11, H - 11]) for (const x of [22, CX, W - 22]) curl(x, y, 0); for (const x of [11, W - 11]) for (const y of [50, 97, 143, 190]) curl(x, y, 1.57);
        rect(c, 23, 23, W - 46, H - 46, radial(c, CX, 100, 120, '#6a4a2a', '#2a1a10', '#0e0806')); const s = style({ box: [44, 58, 47, 124], w: contrast(17, 5), serif: [26, 4], ball: 7 }); type(c, n, s, 'rgba(0,0,0,0.6)', 0, 4, 4); type(c, n, s, vertical(c, 50, 190, '#fff4d8', '#e0b888', '#a87048'));
    },
    delft_tile(c, n, r) {
        fillAll(c, '#f2f5f8'); const b = ['#1a3f8c', '#3a62b0', '#7a9ad0']; frame(c, 5, 5, W - 10, H - 10, b[0], 2); frame(c, 10, 10, W - 20, H - 20, b[2], 1);
        for (const [x, y, a] of [[12, 12, 0], [W - 12, 12, 1.57], [W - 12, H - 12, 3.14], [12, H - 12, 4.71]]) { c.save(); c.translate(x, y); c.rotate(a); for (let i = 0; i < 3; i++) { c.strokeStyle = b[i]; c.lineWidth = 2.6 - i * 0.6; c.beginPath(); c.arc(0, 0, 14 + i * 7, 0, 1.57); c.stroke(); } leaf(c, 6, 6, 26, 0.78, b[1], '#f2f5f8'); c.restore(); }
        for (const [x, y] of [[CX, 22], [CX, H - 22]]) blossom(c, x, y, 11, b[1], b[0], 7); const s = style({ box: [39, 46, 57, 148], w: contrast(19, 8), serif: [28, 5], ball: 8 }); type(c, n, s, b[2], 2.5); inside(c, n, s, (q) => { fillAll(q, b[0]); for (let i = 0; i < 60; i++) { const x = r() * W, y = r() * H; line(q, [[x, y], [x + 4, y + 20]], 'rgba(120,154,208,0.5)', 2); } });
    },
    moorish_tiles(c, n) {
        fillAll(c, '#0f5a6a'); for (let y = 0; y < H + 30; y += 30) for (let x = 0; x < W + 30; x += 33.75) { star(c, x, y, 17, '#f2ead4', 8, 0.7, 0); star(c, x, y, 13, '#c88a24', 8, 0.7, 0); star(c, x, y, 8, '#14305a', 8, 0.7, 0); c.save(); c.translate(x + 16.9, y + 15); c.rotate(0.785); rect(c, -5, -5, 10, 10, '#b8402a'); c.restore(); }
        const s = style({ w: 19, box: [38, 38, 59, 164] }); type(c, n, s, '#f2ead4', 8); type(c, n, s, '#c88a24', 5); type(c, n, s, '#14305a', 2.5); type(c, n, { ...s, w: 5 }, '#f2ead4');
    },
    celtic_knot(c, n) {
        fillAll(c, '#0b2a1a'); for (let y = -8; y < H + 10; y += 16) for (let x = -8; x < W + 10; x += 16) { ring(c, x, y, 11, '#164a2c', 3); }
        const base = style({ box: [35, 35, 65, 170], w: 5 }); type(c, n, { ...base, w: 30 }, '#0b2a1a', 1);
        for (const g of layout(n, base.box)) for (const L of lines(g, base)) { const amp = isDigit(n) ? 8 : 5.5, len = Math.max(1, Math.round(L.len / 34)) * Math.PI / L.len * (L.closed ? 2 : 1) , strand = (m) => L.map((p) => { const o = m * amp * Math.cos(p.s * len); return [p.x - Math.sin(p.a) * o, p.y + Math.cos(p.a) * o]; }); const A = strand(1), B = strand(-1), draw = (q, i0, i1) => { const part = q.slice(Math.max(0, i0), i1); if (part.length > 1) { line(c, part, '#0b2a1a', 9); line(c, part, '#e0a83a', 6); line(c, part, '#ffe9a8', 1.6); } }; draw(A, 0, A.length); draw(B, 0, B.length); let k = 0; for (let i = 1; i < L.length; i++) if (Math.cos(L[i].s * len) * Math.cos(L[i - 1].s * len) <= 0 && k++ % 2) draw(A, i - 7, i + 7); }
        if (n === 'colon') for (const y of COLON) { ring(c, CX, y, 11, '#e0a83a', 6); disc(c, CX, y, 4, '#ffe9a8'); }
    },
    papel_picado(c, n, r) {
        fillAll(c, vertical(c, 0, H, '#3a90d8', '#a0d8f0')); const col = ['#e8287a', '#f0781e', '#7a2ab8', '#1a9a6a', '#d8242a'][num(n) % 5]; line(c, [[0, 10], [W, 10]], '#fff', 2); layer(c, (q) => {
            rect(q, 6, 10, 123, 204, col); for (let x = 6; x < 128; x += 20.5) poly(q, [[x, 214], [x + 20.5, 214], [x + 10.2, 234]], col); q.globalCompositeOperation = 'destination-out'; const s = style({ w: 17, box: [42, 50, 51, 128] }); type(q, n, s, '#000');
            for (const m of [-1, 1]) { for (let i = 0; i < 6; i++) { blossom(q, CX + m * 50, 40 + i * 30, 9, '#000', col, 6); } for (let i = 0; i < 5; i++) poly(q, [[CX + m * 38, 52 + i * 30], [CX + m * 42, 57 + i * 30], [CX + m * 38, 62 + i * 30], [CX + m * 34, 57 + i * 30]], '#000'); }
            for (let i = 0; i < 11; i++) { disc(q, 17 + i * 10, 22, 3, '#000'); poly(q, [[12 + i * 10.2, 206], [17 + i * 10.2, 196], [22 + i * 10.2, 206]], '#000'); } star(q, CX, 36, 8, '#000', 8); star(q, CX, 188, 8, '#000', 8); }); void r;
    },
    dazzle_camouflage(c, n) {
        fillAll(c, '#e8e6de'); const band = (q, a, w, col, off = 0) => { q.save(); q.translate(CX, CY); q.rotate(a); for (let i = -12; i < 12; i++) rect(q, i * w * 2 + off, -200, w, 400, col); q.restore(); }; c.save(); c.beginPath(); c.moveTo(0, 0); c.lineTo(W, 0); c.lineTo(0, 150); c.clip(); band(c, 0.5, 9, '#14161c'); c.restore(); c.save(); c.beginPath(); c.moveTo(W, 0); c.lineTo(W, H); c.lineTo(0, H); c.lineTo(0, 150); c.clip(); band(c, -0.9, 7, '#24508a'); c.restore();
        const s = style({ set: 'a', w: 29, ends: 'flat', square: true }); type(c, n, s, '#e8e6de', 5); inside(c, n, s, (q) => { fillAll(q, '#e84a2a'); band(q, 1.2, 6, '#14161c'); });
    },
    risograph(c, n, r) {
        fillAll(c, '#f5f0e4'); c.globalCompositeOperation = 'multiply'; const s = style({ set: 'g', w: 27 }); disc(c, 46, 74, 44, '#ffd23a'); rect(c, 52, 130, 83, 84, '#ff6f9a'); type(c, n, s, '#ff5a78', 0, -3, -2); type(c, n, s, '#2ab0c8', 0, 4, 3); for (let y = 0; y < H; y += 5) for (let x = (y / 5 % 2) * 2.5; x < 70; x += 5) if (y > 150) disc(c, x, y, 1.3, '#2ab0c8'); c.globalCompositeOperation = 'source-over'; grain(c, r, 1100, 'rgba(60,40,40,0.07)', 'rgba(255,252,240,0.4)', 0.9);
    },
    linocut_leaves(c, n, r) {
        fillAll(c, '#163a34'); for (let i = 0; i < 44; i++) { const x = r() * W, y = r() * H, a = r() * 6; leaf(c, x, y, 26 + r() * 16, a, '#f0e8d2'); c.save(); c.translate(x, y); c.rotate(a); for (let k = 1; k < 7; k++) for (const m of [-1, 1]) line(c, [[k * 5, 0], [k * 5 + 4, m * 6]], '#163a34', 1.5); line(c, [[0, 0], [36, 0]], '#163a34', 1.6); c.restore(); }
        const s = style({ w: 23 }); type(c, n, s, '#163a34', 8); inside(c, n, s, (q) => { fillAll(q, '#f0e8d2'); for (let i = 0; i < 40; i++) { const x = r() * W, y = r() * H; line(q, [[x, y], [x + 9, y - 3]], '#163a34', 1.2); } });
    },
    cyanotype(c, n, r) {
        fillAll(c, radial(c, CX, CY, 150, '#1c5aa0', '#0c3a78', '#08244e')); const fern = (x, y, a, l) => { for (let i = 0; i < 15; i++) { const t = i / 15, px = x + Math.cos(a) * l * t, py = y + Math.sin(a) * l * t; for (const m of [-1, 1]) leaf(c, px, py, 24 * (1 - t) + 3, a + m * 1.05, 'rgba(225,238,250,0.6)'); } line(c, [[x, y], [x + Math.cos(a) * l, y + Math.sin(a) * l]], '#dceaf8', 1.6); };
        fern(6, 238, -1.1, 130); fern(132, 236, -2, 120); fern(128, 4, 2.2, 90); fern(4, 6, 0.9, 84); const s = style({ w: 14, box: [40, 44, 55, 152] }); blurred(c, 5, () => type(c, n, s, '#0a2c5e', 9)); blurred(c, 0.7, () => type(c, n, s, '#f4faff')); grain(c, r, 300, 'rgba(4,20,50,0.2)', 'rgba(220,235,255,0.1)');
    },
    atomic_age(c, n, r) {
        fillAll(c, '#f3e6c6'); const cs = ['#e0662c', '#2a9a94', '#e8b42c', '#3a3a3a']; for (const [x, y, k, i] of [[24, 30, 16, 0], [112, 50, 20, 1], [18, 130, 12, 2], [118, 150, 14, 0], [30, 212, 20, 1], [108, 220, 13, 2]]) { for (let a = 0; a < 8; a++) line(c, [[x, y], [x + Math.cos(a * 0.785) * k * (a % 2 ? 0.6 : 1), y + Math.sin(a * 0.785) * k * (a % 2 ? 0.6 : 1)]], cs[i], 1.8); disc(c, x, y, 3, cs[3]); }
        c.save(); c.translate(CX, CY); c.rotate(-0.3); oval(c, 0, 0, 58, 88, '#2a9a94'); oval(c, 7, -9, 50, 74, '#f3e6c6'); c.restore(); const s = style({ w: (p) => 9 + 15 * Math.abs(p.v - 0.5) * 1.6, warp: (x, y) => [x + (CY - y) * 0.12, y] }); type(c, n, s, '#e0662c', 0, 4, 4); type(c, n, s, '#2c2622'); void r;
    },
    swiss_poster(c, n) {
        fillAll(c, '#e3211c'); const s = style({ set: 'g', w: 34, ends: 'flat', square: true, box: [30, 62, 75, 158] }); type(c, n, s, '#fff'); for (let i = 0; i < 4; i++) rect(c, 12 + i * 29, 14, 24, 1.5, '#fff'); for (let i = 0; i < 4; i++) for (let k = 0; k < 4 - i % 2; k++) rect(c, 12 + i * 29, 20 + k * 5, 14 + (i * 7 + k * 5) % 10, 2, '#fff');
    },
    concrete_brutalism(c, n, r) {
        fillAll(c, vertical(c, 0, H, '#8fa0ac', '#c8d0d2')); const s = style({ set: 'a', w: 25, ends: 'flat', square: true, box: [28, 30, 64, 164] }); extrude(c, n, s, '#4c4a46', 24, 0.9, 0.7); inside(c, n, s, (q) => { fillAll(q, vertical(q, 0, H, '#c4c0b6', '#98948a')); for (let y = 0; y < H; y += 16) line(q, [[0, y], [W, y]], 'rgba(60,56,50,0.4)', 1); for (let y = 8; y < H; y += 16) for (let x = 10; x < W; x += 22) disc(q, x, y, 1.6, 'rgba(50,46,40,0.6)'); grain(q, r, 900, 'rgba(40,36,30,0.16)', 'rgba(255,255,250,0.16)', 1.2); for (let i = 0; i < 9; i++) { const x = r() * W; rect(q, x, r() * 160, 4, 40, 'rgba(60,50,40,0.13)'); } });
    },
    torn_posters(c, n, r) {
        const tear = (x, y, w, h, col) => { const p = []; for (let i = 0; i < 40; i++) { const t = i / 10, k = Math.floor(t), f = t - k, j = (r() - 0.5) * 7; p.push(k === 0 ? [x + w * f, y + j] : k === 1 ? [x + w + j, y + h * f] : k === 2 ? [x + w * (1 - f), y + h + j] : [x + j, y + h * (1 - f)]); } trace(c, p); c.closePath(); c.fillStyle = col; c.fill(); c.strokeStyle = '#f6f2ea'; c.lineWidth = 2.4; c.stroke(); };
        fillAll(c, '#5a5650'); for (let i = 0; i < 17; i++) tear(r() * 110 - 25, r() * 210 - 20, 30 + r() * 60, 24 + r() * 60, pick(r, ['#e8432e', '#1f6ab0', '#f4c430', '#222', '#e88aa8', '#2a8a5a', '#efe6d2'])); const s = style({ set: 'g', w: 25, ends: 'flat', box: [36, 38, 63, 164] }); type(c, n, s, '#f6f2ea', 7); inside(c, n, s, (q) => { fillAll(q, '#141414'); for (let i = 0; i < 26; i++) { const x = r() * W, y = r() * H; poly(q, [[x, y], [x + 14 * r(), y + 4], [x + 5, y + 12 * r()]], '#f6f2ea'); } });
    },

    // ---- Typography ----
    fashion_serif(c, n) { fillAll(c, '#f6d3d3'); const s = style({ box: [31, 40, 73, 160], w: contrast(27, 2.4), serif: [36, 2.2], ball: 9, dot: 9 }); type(c, n, s, '#131013'); },
    fat_face(c, n) { fillAll(c, '#f4c52a'); const s = style({ box: [40, 40, 56, 158], w: contrast(46, 7), serif: [56, 7], ball: 14, dot: 15 }); type(c, n, s, '#c8301e', 0, 4, 4); type(c, n, s, '#1a1416'); },
    wood_type(c, n, r) { fillAll(c, '#cfa76a'); for (let i = 0; i < 26; i++) wavy(c, i * 10, 2 + r() * 2, 90 + r() * 60, 'rgba(90,52,18,0.35)', 1, r() * 6); const s = style({ box: [38, 34, 59, 170], w: contrast(28, 13), serif: [48, 15], ball: 11 }); type(c, n, s, '#fff0cf', 0, -1.5, -1.5); type(c, n, s, '#4a2408', 0, 2, 2); inside(c, n, s, (q) => { fillAll(q, '#7a3c14'); for (let i = 0; i < 40; i++) wavy(q, i * 6, 1.5, 100, 'rgba(40,16,4,0.35)', 1, i); }); },
    blackletter(c, n, r) { paper(c, r, '#e9dcb8'); const s = style({ set: 'a', pen: [-0.785, 12, 1.5], box: [36, 42, 63, 146] }); type(c, n, s, '#1b1310'); for (const m of [-1, 1]) { line(c, [[CX - 44, CY + m * 98], [CX + 44, CY + m * 98]], '#9a1c1c', 2); star(c, CX, CY + m * 98, 8, '#9a1c1c', 4, 0.35); } },
    typewriter(c, n, r) { paper(c, r, '#f2ecda', 'rgba(120,110,90,0.12)'); for (let i = 0; i < 13; i++) if (i < 4 || i > 9) for (let x = 14; x < 120; x += 7) if (r() < 0.82) { const y = 16 + i * 17.5; rect(c, x, y, 4.5, 6, `rgba(40,36,34,${0.25 + r() * 0.3})`); } rect(c, 0, 78, W, 86, '#f2ecda'); const s = style({ box: [44, 60, 47, 116], w: 9, serif: [27, 8], ball: 8, dot: 8 }); type(c, n, s, 'rgba(150,20,20,0.35)', 0, 1.8, 1.4); inside(c, n, s, (q) => { fillAll(q, '#201c1c'); grain(q, r, 800, 'rgba(0,0,0,0)', 'rgba(242,236,218,0.5)', 1); }); },
    crate_stencil(c, n, r) { fillAll(c, '#b98d56'); for (let y = 0; y < H; y += 60) { rect(c, 0, y, W, 58, mix('#b98d56', '#6a4420', r() * 0.3)); for (let i = 0; i < 7; i++) wavy(c, y + 6 + i * 8, 1.6, 80, 'rgba(80,46,16,0.35)', 1, r() * 6); rect(c, 0, y + 58, W, 2, '#3a2410'); for (const x of [8, W - 8]) disc(c, x, y + 30, 2.6, '#4a4a4a'); } layer(c, (q) => { const s = style({ w: contrast(26, 17), ends: 'flat', square: true }); type(q, n, s, '#1c1a18'); q.globalCompositeOperation = 'destination-out'; if (n !== 'colon') { rect(q, CX - 3, 0, 6, H, '#000'); } grain(q, r, 700, 'rgba(0,0,0,0.5)', 'rgba(0,0,0,0.25)', 1); }); },
    circus_poster(c, n) { fillAll(c, '#f6e3b4'); rays(c, CX, CY, 14, '#e8c070'); frame(c, 6, 6, W - 12, H - 12, '#a81e1e', 4); for (const x of [16, W - 16]) for (const y of [16, H - 16]) star(c, x, y, 8, '#1f4a8c'); const s = style({ box: [38, 40, 59, 160], w: contrast(25, 14), serif: [44, 13], ball: 11 }); extrude(c, n, s, '#1f4a8c', 8, 0.9, 0.9, 2); type(c, n, s, '#f6e3b4', 2.5); inside(c, n, s, (q) => { rect(q, 0, 0, W, 120, '#d8281e'); rect(q, 0, 120, W, 120, '#a81414'); for (let x = 0; x < W; x += 5) rect(q, x, 112, 2.4, 16, '#f6e3b4'); }); },
    sign_painter(c, n) { fillAll(c, '#0f3f3c'); const s = style({ box: [36, 40, 63, 146], w: contrast(21, 8), warp: (x, y) => [x + (CY - y) * 0.2, y], ball: 8 }); extrude(c, n, s, '#d8481e', 9, -0.8, 0.8); type(c, n, s, '#0f3f3c', 2); type(c, n, s, '#fdf0cc'); type(c, n, { ...s, w: 2.4, ball: 0 }, '#e8b03a', 0, -3, -2); c.strokeStyle = '#e8b03a'; c.lineWidth = 5; c.lineCap = 'round'; c.beginPath(); c.moveTo(14, 220); c.bezierCurveTo(50, 200, 90, 232, 122, 208); c.stroke(); },
    chalk_lettering(c, n, r) { fillAll(c, '#23302b'); blurred(c, 12, () => { for (let i = 0; i < 7; i++) oval(c, r() * W, r() * H, 40, 14, 'rgba(230,240,230,0.09)', r() * 3); }); const s = style({ box: [38, 42, 59, 150], w: contrast(20, 9), serif: [32, 6], ball: 9 }); layer(c, (q) => { type(q, n, s, '#f4f2e8', 2.5); q.globalCompositeOperation = 'destination-out'; type(q, n, s, '#000'); q.globalCompositeOperation = 'source-over'; inside(q, n, s, (z) => { for (let i = -H; i < W; i += 5) line(z, [[i, H], [i + H, 0]], 'rgba(255,214,120,0.95)', 2); }); q.globalCompositeOperation = 'destination-out'; grain(q, r, 2200, 'rgba(0,0,0,0.5)', 'rgba(0,0,0,0.3)', 0.9); }); for (const m of [-1, 1]) { c.strokeStyle = 'rgba(244,242,232,0.8)'; c.lineWidth = 2; c.beginPath(); c.moveTo(CX - 40, CY + m * 98); c.bezierCurveTo(CX - 14, CY + m * 88, CX - 10, CY + m * 108, CX, CY + m * 98); c.bezierCurveTo(CX + 10, CY + m * 88, CX + 14, CY + m * 108, CX + 40, CY + m * 98); c.stroke(); } },
    deco_inline(c, n) { fillAll(c, '#0c0c12'); const s = style({ set: 'g', w: 29, ends: 'flat', square: true, box: [33, 34, 69, 172] }); type(c, n, s, slant(c, 0, 0, W, H, '#ffe9b0', '#c8963a', '#fff4d0')); for (const o of [0.62, 0.34, 0.1]) { type(c, n, { ...s, w: 29 * o + 2.4 }, '#0c0c12'); type(c, n, { ...s, w: 29 * o }, slant(c, 0, 0, W, H, '#ffe9b0', '#c8963a', '#fff4d0')); } },
    hairline(c, n) { fillAll(c, '#0b0f14'); const s = style({ set: 'g', w: 3.2, box: [18, 26, 99, 188], dot: 5 }); glow(c, 'rgba(160,220,255,0.6)', 8, () => type(c, n, s, '#f2faff')); },
    ransom_note(c, n, r) { fillAll(c, '#8c7a62'); grain(c, r, 700); const items = isDigit(n) ? [[n, 14, 22, 106, 196]] : isLetters(n) ? [[n[0].toUpperCase(), 22, 12, 84, 104], ['M', 30, 124, 86, 104]] : n === 'colon' ? [['.', 44, 72, 40, 40], ['.', 50, 132, 40, 40]] : []; items.forEach(([ch, x, y, w, h], i) => { const [bg, fg] = pick(r, [['#f4e8c8', '#1a1a1a'], ['#d8241e', '#fff'], ['#1c1c1c', '#ffe13a'], ['#2a62b8', '#fff'], ['#f0a0b8', '#5a1030'], ['#fff', '#d8241e']]); c.save(); c.translate(x + w / 2, y + h / 2); c.rotate((r() - 0.5) * 0.16); const j = () => (r() - 0.5) * 9; const p = [[-w / 2 + j(), -h / 2 + j()], [w / 2 + j(), -h / 2 + j()], [w / 2 + j(), h / 2 + j()], [-w / 2 + j(), h / 2 + j()]]; c.save(); c.translate(4, 5); poly(c, p, 'rgba(0,0,0,0.4)'); c.restore(); poly(c, p, bg); const s = pick(r, [style({ w: contrast(26, 9), serif: [38, 7] }), style({ set: 'a', w: 22, ends: 'flat' }), style({ set: 'g', w: 25, ends: 'flat' }), style({ w: 13, serif: [32, 11], ball: 9 })]); if (ch === '.') disc(c, 0, 0, 11, fg); else inkGlyph(c, [ch, -w * 0.3, -h * 0.37, w * 0.6, h * 0.74], s, fg, 0, h / 200); c.restore(); void i; }); },
    metal_type(c, n) { fillAll(c, '#15171a'); for (let i = 0; i < 5; i++) for (let j = 0; j < 7; j++) { rect(c, i * 28 - 3, j * 36 - 6, 26, 34, vertical(c, j * 36 - 6, j * 36 + 28, '#4a4e54', '#2a2d31')); } rect(c, 14, 14, 107, 212, slant(c, 0, 0, W, H, '#e4e8ec', '#8a9098', '#c4cad0'), 3); rect(c, 19, 19, 97, 202, slant(c, 0, 0, W, H, '#8a9098', '#aab0b8', '#6a7078'), 2); const s = style({ box: [42, 48, 51, 144], w: contrast(20, 8), serif: [32, 6], ball: 9 }); extrude(c, n, s, '#40454c', 5, 0.7, 0.9); type(c, n, s, slant(c, 0, 30, W, 200, '#ffffff', '#b8c0c8', '#f4f8fc')); },
    printout(c, n) { fillAll(c, '#f4f6ee'); for (let y = 0; y < H; y += 32) rect(c, 0, y, W, 16, '#d2ead0'); for (let y = 8; y < H; y += 16) for (const x of [6, W - 6]) disc(c, x, y, 3, '#3a3c3a'); for (const x of [12.5, W - 12.5]) for (let y = 0; y < H; y += 5) rect(c, x, y, 1, 2.6, '#a8b0a8'); const hit = hitTest(n, style({ w: 18, box: [38, 34, 59, 172] })); for (let y = 10; y < H - 8; y += 3.6) for (let x = 20; x < W - 18; x += 3.6) if (hit(x, y)) disc(c, x, y, 1.75, '#2a2a4a'); },
    label_tape(c, n) { fillAll(c, '#ded6c4'); c.save(); c.translate(CX, CY); c.rotate(-0.05); c.translate(-CX, -CY); rect(c, 22, 16, 97, 214, 'rgba(0,0,0,0.3)', 5); rect(c, 17, 11, 97, 214, across(c, 17, 114, '#c81e28', '#e8404a', '#b01420'), 5); const s = style({ set: 's', w: 15, box: [40, 46, 51, 144] }); blurred(c, 3, () => type(c, n, s, '#ffd8d8', 3)); type(c, n, s, '#f4eeee'); type(c, n, { ...s, w: 8 }, '#ffffff', 0, -1, -1); c.restore(); },
    banknote(c, n) { fillAll(c, '#dfe8d4'); for (let k = 0; k < 9; k++) { const p = []; for (let i = 0; i <= 720; i += 2) { const a = i / 180 * Math.PI, q = 52 + 26 * Math.sin(a * 6 + k * 0.35); p.push([CX + Math.cos(a) * q * 0.82, CY + Math.sin(a) * q * 1.3]); } line(c, p, k % 2 ? 'rgba(30,110,90,0.55)' : 'rgba(150,60,90,0.45)', 0.7); } frame(c, 5, 5, W - 10, H - 10, '#2a5a48', 2); frame(c, 9, 9, W - 18, H - 18, '#2a5a48', 0.8); const s = style({ box: [42, 54, 51, 132], w: contrast(22, 7), serif: [34, 5], ball: 9 }); type(c, n, s, '#dfe8d4', 5); inside(c, n, s, (q) => { fillAll(q, '#dfe8d4'); for (let y = 0; y < H; y += 2.6) line(q, [[0, y], [W, y + 6]], '#123c30', 1.5); }); layer(c, (q) => { type(q, n, s, '#123c30', 1.3); q.globalCompositeOperation = 'destination-out'; type(q, n, s, '#000'); }); },
    raffle_ticket(c, n) { fillAll(c, '#3a2a5a'); layer(c, (q) => { rect(q, 14, 10, 107, 220, '#f7b53a', 6); q.globalCompositeOperation = 'destination-out'; for (const x of [14, 121]) for (let y = 24; y < 230; y += 16) disc(q, x, y, 4.5, '#000'); }); frame(c, 26, 22, 83, 196, '#b8481e', 2); for (let x = 30; x < 108; x += 7) { rect(c, x, 46, 3.6, 1.6, '#b8481e'); rect(c, x, 194, 3.6, 1.6, '#b8481e'); } for (let i = 0; i < 3; i++) { star(c, 48 + i * 20, 34, 5, '#b8481e'); star(c, 48 + i * 20, 206, 5, '#b8481e'); } type(c, n, style({ set: 's', w: 15, box: [44, 62, 47, 116], ends: 'flat' }), '#6a1e14'); },
    number_plate(c, n) { fillAll(c, '#23262b'); rect(c, 5, 18, 125, 204, '#f8d21c', 12); frame(c, 10, 23, 115, 194, '#16181c', 3, 9); for (const y of [32, 208]) disc(c, CX, y, 4, '#8a8a8a'); type(c, n, style({ set: 's', w: 17, box: [36, 52, 63, 136], ends: 'flat', square: true }), '#16181c'); },
    motorway_sign(c, n) { fillAll(c, vertical(c, 0, H, '#7ab4e0', '#d8ecf4')); rect(c, 34, 200, 8, 40, '#9aa0a4'); rect(c, 93, 200, 8, 40, '#9aa0a4'); rect(c, 7, 10, 121, 198, '#0a6b3c', 14); frame(c, 12, 15, 111, 188, '#fff', 4, 10); type(c, n, style({ w: 18, box: [40, 42, 55, 134] }), '#fff'); },
    station_tiles(c, n, r) { for (let y = 0, k = 0; y < H; y += 20, k++) for (let x = -(k % 2) * 17; x < W; x += 34) { rect(c, x, y, 33, 19, mix('#f4f4ee', '#c8ccc8', r() * 0.5)); rect(c, x + 1, y + 1, 31, 3, 'rgba(255,255,255,0.8)'); } rect(c, 8, 40, 119, 160, '#123a7a'); frame(c, 8, 40, 119, 160, '#d8a42a', 5); frame(c, 14, 46, 107, 148, '#1a8a6a', 3); type(c, n, style({ set: 'a', w: 14, box: [42, 62, 51, 116], ends: 'flat', square: true }), '#fbf8ec'); for (let i = 0; i < 40; i++) line(c, [[8 + i * 3.1, 200], [8 + i * 3.1, 40]], 'rgba(0,0,0,0.09)', 0.6); },
    enamel_number(c, n) { fillAll(c, '#8c4a34'); bricks(c, rng('e'), '#a05a40', '#5a3428', 18, 40); rect(c, 13, 26, 113, 196, 'rgba(0,0,0,0.45)', 16); rect(c, 10, 20, 115, 198, slant(c, 0, 20, W, 218, '#2a5ab8', '#123a8c', '#0c2a6a'), 16); frame(c, 16, 26, 103, 186, '#fff', 4, 11); const s = style({ box: [44, 54, 47, 130], w: contrast(17, 8), serif: [28, 5], ball: 8 }); type(c, n, s, '#fff'); poly(c, [[10, 90], [10, 40], [30, 20], [70, 20]], 'rgba(255,255,255,0.13)'); for (const y of [34, 204]) ball(c, CX, y, 3.4, '#fff', '#b0b4b8', '#50545a'); },
    stone_inscription(c, n, r) { fillAll(c, slant(c, 0, 0, W, H, '#e8e0d0', '#cfc4b0')); for (let i = 0; i < 8; i++) { let x = r() * W, y = 0; const p = []; while (y < H) { p.push([x, y]); x += (r() - 0.5) * 16; y += 14; } line(c, p, 'rgba(150,130,110,0.25)', 1 + r() * 2); } grain(c, r, 500); const s = style({ box: [40, 46, 55, 148], w: contrast(18, 8), serif: [28, 4], ball: 5 }); type(c, n, s, '#fffaf0', 0, 1.8, 2); type(c, n, s, '#7a6a54'); inside(c, n, s, (q) => { fillAll(q, '#a8977c'); q.drawImage(stamp(n, s, '#6a5a44'), -3, -3); q.drawImage(stamp(n, { ...s, w: contrast(8, 3), serif: null, ball: 0 }, '#8a785e'), 1, 1); }); rect(c, 14, 20, W - 28, 1.6, '#a8977c'); rect(c, 14, H - 22, W - 28, 1.6, '#a8977c'); },
    dithered(c, n) { const B = [0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5], hit = hitTest(n, style({ w: 25 })), q = 3; fillAll(c, '#0a2a22'); c.fillStyle = '#9af0b8'; for (let y = 0; y < H / q; y++) for (let x = 0; x < W / q; x++) { const X = x * q + 1, Y = y * q + 1, v = hit(X, Y) ? 0.98 - Math.abs(Y - 80) / 420 : hit(X - 7, Y - 7) ? 0 : 0.1 + Y / H * 0.5; if (v * 16 > B[(y % 4) * 4 + x % 4]) c.fillRect(x * q, y * q, q, q); } },
    digits_in_digit(c, n) { fillAll(c, '#0d1020'); const hit = hitTest(n, style({ w: 27 })), ch = isDigit(n) ? n : isLetters(n) ? n[0].toUpperCase() : '0'; for (let y = 6, j = 0; y < H; y += 10, j++) for (let x = 5, i = 0; x < W; x += 8, i++) { const h = hit(x, y), d = h ? ch : String((i * 7 + j * 3) % 10); pixelText(c, d, x, y, h ? 1.35 : 1.05, h ? hsl(170 + y * 0.45, 100, 74) : '#1a2038'); } },
    construction_sketch(c, n, r) { paper(c, r, '#f6f1e2'); const s = style({ set: 'g', w: 22, box: [36, 38, 63, 164] }), p = 'rgba(70,80,110,0.5)'; for (const x of [25, 36, 67.5, 99, 110]) line(c, [[x, 6], [x, H - 6]], p, 0.7); for (const y of [27, 38, 120, 202, 213]) line(c, [[6, y], [W - 6, y]], p, 0.7); for (const [x, y, q] of [[CX, 78, 40], [CX, 78, 26], [CX, 164, 44], [CX, 164, 28]]) ring(c, x, y, q, p, 0.8); for (let i = 0; i < 4; i++) { layer(c, (z) => { type(z, n, s, 'rgba(40,44,60,1)', 1, (r() - 0.5) * 2, (r() - 0.5) * 2); z.globalCompositeOperation = 'destination-out'; type(z, n, s, '#000', 0.1, (r() - 0.5) * 1.5, (r() - 0.5) * 1.5); }); } inside(c, n, s, (z) => { for (let i = -H; i < W; i += 4) line(z, [[i, H], [i + 150, 0]], 'rgba(50,56,80,0.4)', 1); }); line(c, [[118, 44], [104, 60]], '#c83a2a', 1.4); },
    tall_poster(c, n) { fillAll(c, '#ff5a36'); type(c, n, style({ set: 's', w: 34, ends: 'flat', square: true, box: [31, 18, 73, 204], dot: 16 }), '#1b1030'); },
    bubble_letters(c, n) { fillAll(c, '#3ac0e8'); for (let i = 0; i < 18; i++) disc(c, (i * 47) % W, (i * 61) % H, 4 + i % 5, 'rgba(255,255,255,0.25)'); const s = style({ w: (p) => 36 + 6 * Math.sin(p.s / 20), box: [38, 38, 58, 162], dot: 20 }); type(c, n, s, '#1a1a4a', 5, 3, 4); type(c, n, s, '#1a1a4a', 4); type(c, n, s, vertical(c, 20, 220, '#ff9ad8', '#ff4aa0')); type(c, n, { ...s, w: 5, dot: 4 }, 'rgba(255,255,255,0.9)', 0, -9, -9); },
    rope_knots(c, n) { fillAll(c, vertical(c, 0, H, '#1c4a66', '#0e2a3e')); const s = style({ w: 16 }); type(c, n, s, 'rgba(0,0,0,0.45)', 1, 5, 6); type(c, n, s, '#5a3c18', 2); type(c, n, s, '#d8b070'); inside(c, n, s, (q) => { fillAll(q, '#d2a864'); for (const g of layout(n, s.box)) for (const L of lines(g, s)) for (let i = 0; i < L.length; i += 5) { const p = L[i], a = p.a + 0.75; line(q, [[p.x - Math.cos(a) * 12, p.y - Math.sin(a) * 12], [p.x + Math.cos(a) * 12, p.y + Math.sin(a) * 12]], '#7a5424', 1.6); } }); type(c, n, { ...s, w: 3, dot: 2 }, 'rgba(255,240,200,0.45)', 0, -3, -3); },
    weights(c, n) { fillAll(c, '#f1efe9'); const s = style({ set: 'g', box: [34, 36, 67, 168] }); [['#ffd9c8', 46], ['#ffab88', 34], ['#ff7a4a', 23], ['#d8431c', 13], ['#4a1408', 4]].forEach(([col, w]) => type(c, n, { ...s, w, dot: w / 2 }, col)); },
    ribbon_script(c, n) { fillAll(c, '#fbe9ec'); const s = style({ pen: [0.5, 10, 1], box: [36, 42, 63, 156], warp: (x, y) => [x + (CY - y) * 0.13, y] }); type(c, n, s, 'rgba(120,30,60,0.2)', 0, 5, 7); inside(c, n, s, (q) => { fillAll(q, '#d83a6a'); for (const g of layout(n, s.box)) for (const L of lines(g, s)) for (const p of L) if (Math.sin(p.a * 2 + 0.6) > 0.25) { q.save(); q.translate(p.x, p.y); q.rotate(0.5); rect(q, -11, -1.4, 22, 2.8, '#ff8aac'); q.restore(); } }); },
    marker_pen(c, n, r) { fillAll(c, '#fffef8'); for (let y = 24; y < H; y += 16) rect(c, 0, y, W, 1, '#cfe2f2'); rect(c, 18, 0, 1.4, H, '#f0a0a8'); const s = style({ w: 15, warp: (x, y, p) => [x + Math.sin(p.s / 23 + 1) * 3 + 4, y + Math.sin(p.s / 17) * 2] }); c.globalCompositeOperation = 'multiply'; for (const g of layout(n, s.box)) for (const L of lines(g, s)) line(c, L.map((p) => [p.x, p.y]), 'rgba(255,230,40,1)', 30); for (let i = 0; i < 2; i++) type(c, n, s, i ? '#3a3a8c' : '#6a6ac8', i ? -1.5 : 0); c.globalCompositeOperation = 'source-over'; void r; },
});
