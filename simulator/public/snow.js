/*
 * The Snow screen saver (SnowAnimation.cpp): the same flakes, sway, drifts and
 * colours. The firmware draws only what moved; a canvas can just draw every display again.
 */
const FLAKES = 14, MAX_DRIFT = 36;
export const SNOW_FRAME_MS = 50;
const random = (n) => Math.floor(Math.random() * n);   // Arduino random(n)

export class Snow {
    constructor(width, height, displays = 6) {
        this.width = width;
        this.height = height;
        this.drift = [];
        this.flakes = [];
        for (let d = 0; d < displays; d++) {
            this.drift.push(new Array(width).fill(0));
            this.flakes.push(Array.from({ length: FLAKES }, () => this.newFlake(true)));
        }
    }

    newFlake(anywhere) {
        const r = 1 + random(3);
        return {
            r,
            x: r + random(this.width - 2 * r),
            y: anywhere ? random(this.height) : -r - random(Math.floor(this.height / 3)),
            speed: 0.3 + r * 0.35 + random(30) / 100,
            phase: random(628) / 100,
        };
    }

    flakeX(f) {
        const x = Math.trunc(f.x + Math.sin(f.phase) * (2 + f.r));
        return Math.min(Math.max(x, f.r), this.width - 1 - f.r);
    }

    // One frame. bottom[d]: how far down the snow goes on display d from the left
    step(bottom) {
        this.flakes.forEach((flakes, d) => {
            const drift = this.drift[d];
            for (let i = 0; i < flakes.length; i++) {
                const f = flakes[i];
                f.y += f.speed;
                f.phase += 0.08;
                const x = this.flakeX(f);
                if (Math.trunc(f.y) + f.r >= bottom[d] - drift[x]) {
                    for (let c = x - f.r; c <= x + f.r; c++) {    // settle(): slides off steps of 2 px or more
                        if (c < 0 || c >= this.width || (c !== x && random(2))) continue;
                        let at = c;
                        for (let n = 0; n < 16; n++) {
                            const left = at > 0 ? at - 1 : at, right = at < this.width - 1 ? at + 1 : at;
                            const lower = drift[left] < drift[right] || (drift[left] === drift[right] && random(2)) ? left : right;
                            if (drift[at] < drift[lower] + 2) break;
                            at = lower;
                        }
                        if (drift[at] < MAX_DRIFT) drift[at]++;
                    }
                    flakes[i] = this.newFlake(false);
                }
            }
        });
    }

    static color(v, brightness) {
        v = Math.floor(v * brightness / 255);
        return `rgb(${Math.floor(v * 7 / 8)},${Math.floor(v * 15 / 16)},${v})`;
    }

    draw(ctx, d, brightness, bottom) {
        ctx.fillStyle = '#000';
        ctx.fillRect(0, 0, this.width, bottom);
        ctx.fillStyle = Snow.color(210, brightness);
        this.drift[d].forEach((h, x) => { if (h > 0) ctx.fillRect(x, bottom - h, 1, h); });
        for (const f of this.flakes[d]) {
            const y = Math.trunc(f.y);
            if (y - f.r < 0) continue;
            ctx.fillStyle = Snow.color(130 + f.r * 40, brightness);
            ctx.beginPath();
            ctx.arc(this.flakeX(f) + 0.5, y + 0.5, f.r + 0.5, 0, 2 * Math.PI);
            ctx.fill();
        }
    }
}
