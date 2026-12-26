#!/usr/bin/env node
// Compiles the firmware's LiveClock.cpp to public/live.wasm: node build.mjs [zig]
// Needs zig (https://ziglang.org, or pip install ziglang) as the C++ compiler.
import { execFileSync } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import { gunzipSync } from 'node:zlib';
import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url));
const file = (name) => fs.readFileSync(path.join(here, '..', '..', 'firmware', 'web', 'src', name));
for (const [name, data] of [['strokes', file('strokes.bin')], ['art', file('art.bin')], ['fair', gunzipSync(file('fair.bin.gz'))], ['films', gunzipSync(file('films.bin.gz'))], ['diorama', gunzipSync(file('diorama.bin.gz'))]]) fs.writeFileSync(path.join(here, name + '.inc'), [...data].join(',').replace(/(.{200}[^,]*,)/g, '$1\n') + '\n');
const compile = (to, ...more) => execFileSync(process.argv[2] || 'zig', ['c++', '-target', 'wasm32-freestanding', '-O2', '-fno-exceptions', '-fno-rtti', '-nostdlib', ...more,
    '-s', '-Wl,--no-entry', path.join(here, 'live.cpp'), '-o', to], { stdio: 'inherit' });
compile(path.join(here, '..', 'public', 'live.wasm'));
// The clock's own web page shows its live faces with it, see web/src/livefaces.js. The large drawings aren't in that one: the clock has them as files.
compile(path.join(here, '..', '..', 'firmware', 'web', 'src', 'live.wasm'), '-DFROM_FILES');
console.log('built public/live.wasm');
