'use strict';
/*
 * Reads the firmware sources and works out what the clock's web socket serves: every config item
 * (key, type, default), which items each settings page gets, and the menu. Nothing here is
 * hand-maintained, so a setting added to the firmware shows up in the simulator by itself.
 *
 * It is a pattern reader, not a C++ parser. It understands the shapes the firmware uses today:
 *   static ByteConfigItem& getX() { static ByteConfigItem x("key", DEFAULT); return x; }
 *   StringConfigItem name("key", maxSize, "default");
 *   StringConfigItem *name = new StringConfigItem("key", maxSize, "default");
 *   IRAMPtrArray<BaseConfigItem*> someSet { &Class::getX(), &name, ... };
 *   CompositeConfigItem someConfig("setname", 0, someSet);
 *   WSConfigHandler handler(rootConfig, "setname", callback, excludes);
 * Anything it can't place is reported in model.warnings rather than guessed.
 */
const fs = require('fs');
const path = require('path');

// --- platformio.ini: the -D flags of one environment -------------------------------------------
function readDefines(iniPath, envName) {
    const sections = {};
    let current = null;
    let lastKey = null;
    for (const raw of fs.readFileSync(iniPath, 'utf8').split(/\r?\n/)) {
        const line = raw.replace(/\s;.*$/, '');
        const section = line.match(/^\[(.+)\]\s*$/);
        if (section) {
            current = sections[section[1]] = {};
            lastKey = null;
            continue;
        }
        if (!current || /^\s*[;#]/.test(raw) || line.trim() === '') continue;
        const kv = line.match(/^(\w[\w.]*)\s*=\s*(.*)$/);
        if (kv) {
            lastKey = kv[1];
            current[lastKey] = [kv[2]];
        } else if (lastKey && /^\s/.test(raw)) {
            current[lastKey].push(line.trim());
        }
    }

    const expand = (lines) => lines.flatMap((l) => {
        const ref = l.match(/^\$\{(\w+)\.build_flags\}$/);
        return ref ? expand((sections[ref[1]] || {}).build_flags || []) : [l];
    });
    if (!sections['env:' + envName]) throw new Error(`No [env:${envName}] in ${iniPath}`);
    // An environment without build_flags takes those of the section it extends, then of [env]
    let flagLines;
    for (let name = 'env:' + envName; name && sections[name] && !flagLines; name = (sections[name].extends || [])[0]) {
        flagLines = sections[name].build_flags;
    }
    const flags = expand(flagLines || (sections.env || {}).build_flags || []);

    const defines = new Map();
    for (const flag of flags) {
        const m = flag.match(/^-D\s*(\w+)(?:=(.*))?$/);
        if (m) defines.set(m[1], m[2] === undefined ? '1' : m[2]);
    }
    return defines;
}

// --- a small preprocessor: keeps only the lines of the active #if branches -----------------------
function evalCondition(expr, defines) {
    let js = expr
        .replace(/\/\/.*$/, '')
        .replace(/defined\s*\(\s*(\w+)\s*\)/g, (_, n) => (defines.has(n) ? '1' : '0'))
        .replace(/defined\s+(\w+)/g, (_, n) => (defines.has(n) ? '1' : '0'))
        .replace(/\b[A-Za-z_]\w*\b/g, (n) => {
            const v = defines.get(n);
            return v !== undefined && /^-?\d+$/.test(v) ? v : '0';
        });
    if (!/^[\d\s()!&|<>=+\-*/%]*$/.test(js)) return false;
    try {
        return !!Function('"use strict"; return (' + js + ');')();
    } catch (e) {
        return false;
    }
}

function preprocess(text, defines) {
    const out = [];
    const stack = [];   // { active, taken }
    const active = () => stack.every((s) => s.active);
    for (const line of text.split(/\r?\n/)) {
        const d = line.match(/^\s*#\s*(ifdef|ifndef|if|elif|else|endif)\b\s*(.*)$/);
        if (!d) {
            // #define and #undef change what later lines see, like ONE_BUTTON in main.cpp or the
            // pins in GLOBAL_DEFINES.h. Function-like macros don't matter here.
            const def = active() && line.match(/^\s*#\s*(define|undef)\s+(\w+)(?!\()(?:\s+(.*?))?\s*(?:\/\/.*)?$/);
            if (def) {
                if (def[1] === 'define') defines.set(def[2], def[3] === undefined || def[3] === '' ? '1' : def[3]);
                else defines.delete(def[2]);
            }
            out.push(active() ? line : '');
            continue;
        }
        const [, kw, rest] = d;
        if (kw === 'ifdef' || kw === 'ifndef' || kw === 'if') {
            const name = rest.trim().split(/\s/)[0];
            const cond = kw === 'ifdef' ? defines.has(name) : kw === 'ifndef' ? !defines.has(name) : evalCondition(rest, defines);
            stack.push({ active: cond, taken: cond });
        } else if (kw === 'elif') {
            const top = stack[stack.length - 1];
            if (top) {
                const cond = !top.taken && evalCondition(rest, defines);
                top.active = cond;
                top.taken = top.taken || cond;
            }
        } else if (kw === 'else') {
            const top = stack[stack.length - 1];
            if (top) {
                top.active = !top.taken;
                top.taken = true;
            }
        } else if (kw === 'endif') {
            stack.pop();
        }
        out.push('');
    }
    return out.join('\n');
}

// --- helpers --------------------------------------------------------------------------------------
function splitArgs(s) {
    const args = [];
    let cur = '';
    let inStr = false;
    for (let i = 0; i < s.length; i++) {
        const c = s[i];
        if (inStr) {
            cur += c;
            if (c === '\\') cur += s[++i];
            else if (c === '"') inStr = false;
        } else if (c === '"') {
            inStr = true;
            cur += c;
        } else if (c === ',') {
            args.push(cur.trim());
            cur = '';
        } else {
            cur += c;
        }
    }
    if (cur.trim()) args.push(cur.trim());
    return args;
}

const unquote = (s) => JSON.parse(s.replace(/\\'/g, "'"));

// --- the model ------------------------------------------------------------------------------------
function buildModel(firmwareDir, envName = 'ipstube_dim') {
    const warnings = [];
    const defines = readDefines(path.join(firmwareDir, 'platformio.ini'), envName);
    const srcDir = path.join(firmwareDir, 'src');
    const files = fs.readdirSync(srcDir).filter((f) => /\.(h|cpp)$/.test(f));
    // Headers first, GLOBAL_DEFINES.h before the others, sharing what they define, as the .cpp files
    // include them. Each .cpp then starts from that, so what one defines doesn't leak into another.
    const sources = {};
    const headers = files.filter((f) => f.endsWith('.h')).sort((a, b) => (a === 'GLOBAL_DEFINES.h' ? -1 : b === 'GLOBAL_DEFINES.h' ? 1 : a.localeCompare(b)));
    const headerDefines = new Map(defines);
    for (const f of headers) sources[f] = preprocess(fs.readFileSync(path.join(srcDir, f), 'utf8'), headerDefines);
    for (const f of files.filter((f) => !f.endsWith('.h'))) {
        sources[f] = preprocess(fs.readFileSync(path.join(srcDir, f), 'utf8'), new Map(headerDefines));
    }
    const all = Object.values(sources).join('\n');

    // enums: NAME -> value, per file, because the same name can mean different things in different
    // classes (IPSClock::MATRIX is 2, ScreenSaver::MATRIX is 1). A default is looked up in its own
    // file first, then in the header of the same name, then anywhere if that is unambiguous.
    const enumsByFile = {};
    const enums = {};          // name -> value, or null when files disagree
    for (const [file, text] of Object.entries(sources)) {
        const local = (enumsByFile[file] = {});
        for (const m of text.matchAll(/enum\s+\w*\s*\{([^}]*)\}/g)) {
            let next = 0;
            for (const part of m[1].replace(/\/\/[^\n]*/g, '').split(',')) {
                const e = part.trim().match(/^(\w+)\s*(?:=\s*(-?\w+))?$/);
                if (!e) continue;
                next = e[2] !== undefined ? (/^-?\d+$/.test(e[2]) ? +e[2] : local[e[2]] ?? next) : next;
                local[e[1]] = next;
                enums[e[1]] = e[1] in enums && enums[e[1]] !== next ? null : next;
                next++;
            }
        }
    }
    const enumValue = (name, file) => {
        const header = file.replace(/\.cpp$/, '.h');
        if (enumsByFile[file] && name in enumsByFile[file]) return enumsByFile[file][name];
        if (enumsByFile[header] && name in enumsByFile[header]) return enumsByFile[header][name];
        if (name in enums) return enums[name] ?? undefined;
        const value = headerDefines.get(name);	// A -D flag or #define, such as NUM_LEDS
        return value !== undefined && /^-?\d+$/.test(value) ? +value : undefined;
    };

    const items = {};      // key -> { type, default, maxSize }
    const byIdent = {};    // getter or variable name -> key
    const addItem = (ident, type, key, argText, file) => {
        const args = splitArgs(argText);
        let def;
        let maxSize;
        if (type === 'String') {
            maxSize = +args[0];
            def = args[1] !== undefined ? unquote(args[1]) : '';
        } else if (type === 'Boolean') {
            def = args[0] === 'true';
        } else {
            const a = args[0];
            def = /^-?\d+$/.test(a) ? +a : enumValue(a, file);
            if (def === undefined) {
                warnings.push(`${file}: default '${a}' of ${key} is not a number or an unambiguous enum, using 0`);
                def = 0;
            }
        }
        if (items[key] && JSON.stringify(items[key].default) !== JSON.stringify(def)) {
            warnings.push(`${file}: ${key} declared twice with different defaults`);
        }
        items[key] = { type: type.toLowerCase(), default: def, ...(maxSize !== undefined ? { maxSize } : {}) };
        if (byIdent[ident] && byIdent[ident] !== key) warnings.push(`${file}: identifier ${ident} maps to ${byIdent[ident]} and ${key}`);
        byIdent[ident] = key;
    };

    for (const [file, text] of Object.entries(sources)) {
        for (const m of text.matchAll(/\b(get\w+)\s*\(\s*\)\s*\{\s*static\s+(\w+)ConfigItem\s+\w+\s*\(\s*"([^"]+)"\s*,\s*(.*?)\)\s*;/g)) {
            addItem(m[1], m[2], m[3], m[4], file);
        }
        for (const m of text.matchAll(/^\s*(?:static\s+)?(\w+)ConfigItem\s*\*?\s*(\w+)\s*(?:=\s*new\s+\w+ConfigItem\s*)?\(\s*"([^"]+)"\s*,\s*(.*?)\)\s*;/gm)) {
            if (m[1] === 'Composite' || m[1] === 'Base') continue;
            addItem(m[2], m[1], m[3], m[4], file);
        }
    }

    // sets: set variable -> [keys]
    const sets = {};
    for (const m of all.matchAll(/IRAMPtrArray<\s*BaseConfigItem\s*\*\s*>\s+(\w+)\s*=?\s*\{([^}]*)\}/g)) {
        const keys = [];
        for (const entry of m[2].replace(/\/\/[^\n]*/g, '').split(',')) {
            const e = entry.trim().match(/^&?\s*(?:\w+::)?(\w+)\s*(?:\(\s*\))?$/);
            if (!e || e[1] === '0') continue;
            if (byIdent[e[1]]) keys.push(byIdent[e[1]]);
            else keys.push({ composite: e[1] });
        }
        sets[m[1]] = keys;
    }
    // composite config items: name -> set variable, and their variable -> name
    const composites = {};
    const compositeVars = {};
    for (const m of all.matchAll(/CompositeConfigItem\s+(\w+)\s*\(\s*"(\w+)"\s*,\s*\w+\s*,\s*(\w+)\s*\)/g)) {
        compositeVars[m[1]] = m[2];
        if (m[2] !== 'root' || !composites.root) composites[m[2]] = m[3];
    }
    const setKeys = (setName) => (sets[composites[setName]] || []).filter((k) => typeof k === 'string');

    // exclude lists
    const excludeLists = {};
    for (const m of all.matchAll(/const\s+char\s*\*\s*(\w+)\s*\[\s*\]\s*=\s*\{([^}]*)\}/g)) {
        excludeLists[m[1]] = [...m[2].matchAll(/"([^"]+)"/g)].map((x) => x[1]);
    }

    // web socket handlers, in the order of their codes
    const handlers = {};
    for (const m of all.matchAll(/WSConfigHandler\s+(\w+)\s*\(\s*rootConfig\s*,\s*"(\w+)"\s*(?:,\s*(\w+))?\s*(?:,\s*(\w+))?\s*\)/g)) {
        handlers[m[1]] = { kind: 'config', name: m[2], callback: m[3] || null, excludes: excludeLists[m[4]] || [] };
    }
    for (const m of all.matchAll(/WSInfoHandler\s+(\w+)\s*\(/g)) handlers[m[1]] = { kind: 'info', name: 'info' };
    for (const m of all.matchAll(/WSMenuHandler\s+(\w+)\s*\(/g)) handlers[m[1]] = { kind: 'menu', name: 'menu' };

    const order = all.match(/IRAMPtrArray<\s*WSHandler\s*\*\s*>\s+wsHandlers\s*\{([^}]*)\}/);
    const pages = [];
    if (!order) warnings.push('wsHandlers list not found');
    else {
        order[1].split(',').map((s) => s.trim().replace(/^&/, '')).filter((s) => s && s !== 'NULL')
            .forEach((ident, code) => {
                const h = handlers[ident];
                if (!h) return warnings.push(`handler ${ident} (code ${code}) not understood`);
                const page = { code, ...h };
                if (h.kind === 'config') page.keys = setKeys(h.name).filter((k) => !h.excludes.includes(k));
                pages.push(page);
            });
    }

    // the menu: WSMenuHandler's JSON snippets, in the order main.cpp lists them
    const menuStrings = {};
    for (const m of all.matchAll(/WSMenuHandler::(\w+)\s*=\s*("(?:[^"\\]|\\.)*")\s*;/g)) menuStrings[m[1]] = JSON.parse(unquote(m[2]));
    const menuOrder = all.match(/IRAMPtrArray<\s*const\s+char\s*\*\s*>\s+items\s*\{([^}]*)\}/);
    const menu = menuOrder
        ? [...menuOrder[1].matchAll(/WSMenuHandler::(\w+)/g)].map((m) => menuStrings[m[1]]).filter(Boolean)
        : Object.values(menuStrings);

    // every key that is stored, i.e. reachable from the root set
    const rootKeys = [];
    const walk = (setVar, seen = new Set()) => {
        if (seen.has(setVar)) return;
        seen.add(setVar);
        for (const k of sets[setVar] || []) {
            if (typeof k === 'string') rootKeys.push(k);
            else if (compositeVars[k.composite]) walk(composites[compositeVars[k.composite]], seen);
        }
    };
    walk(composites.root);
    for (const k of Object.keys(items)) {
        if (!rootKeys.includes(k)) items[k].notStored = true;   // e.g. custom_data, fx: not settings
    }

    return { env: envName, defines: Object.fromEntries(defines), enums, items, pages, menu, warnings };
}

module.exports = { buildModel, readDefines, preprocess };

if (require.main === module) {
    const dir = process.argv[2] || path.join(__dirname, '..', '..', 'firmware');
    console.log(JSON.stringify(buildModel(dir, process.argv[3]), null, 2));
}
