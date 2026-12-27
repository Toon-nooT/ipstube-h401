// The settings model read from the firmware sources must match what the clock really serves.
// Expectations are from EleksTubeIPS v2.1.16, ipstube_dim. A fork feature that adds a setting
// should make "every page has its settings" fail until the new key is listed here.
const test = require('node:test');
const assert = require('node:assert/strict');
const path = require('path');
const { buildModel, preprocess } = require('../lib/firmware-model');

const model = buildModel(path.join(__dirname, '..', '..', 'firmware'), 'ipstube_dim');

test('no warnings', () => {
    assert.deepEqual(model.warnings, []);
});

test('every page has its settings, in the order the clock sends them', () => {
    const pages = Object.fromEntries(model.pages.map((p) => [p.code, [p.name, p.keys || []]]));
    assert.deepEqual(pages, {
        0: ['menu', []],
        1: ['clock', ['date_format', 'time_or_date', 'slide_transition', 'hour_format', 'leading_zero', 'four_digit_display',
            'display_on', 'display_off', 'clock_face', 'dimming', 'brightness_config', 'time_zone']],
        2: ['leds', ['led_pattern', 'led_hue', 'led_saturation', 'led_value', 'breath_per_min', 'hue_per_led']],
        3: ['faces', ['clock_face', 'weather_icons', 'slide_show', 'file_set']],
        4: ['mqtt', ['mqtt_host', 'mqtt_port', 'mqtt_user']],
        5: ['info', []],
        6: ['network', ['static_ip', 'static_gateway', 'static_subnet', 'static_dns1', 'static_dns2', 'time_server']],
        7: ['weather', ['weather_latitude', 'weather_longitude', 'units', 'weather_hue', 'weather_saturation', 'weather_value']],
        8: ['matrix', ['matrix_speed', 'matrix_hue', 'matrix_saturation', 'matrix_value', 'matrix_hue_cycling',
            'matrix_hue_cycle_time', 'screen_saver', 'screen_saver_delay']],
    });
});

test('defaults, including enums and the IPSTube #if branch', () => {
    assert.equal(model.items.hostname.default, 'ipstube');
    assert.equal(model.items.four_digit_display.default, 2);    // FOUR_WITH_WEATHER
    assert.equal(model.items.date_format.default, 1);           // USA
    assert.equal(model.items.dimming.default, 2);               // MATRIX
    assert.equal(model.items.time_zone.maxSize, 63);
    assert.equal(model.items.custom_data.notStored, true);
    assert.equal(model.items.fx, undefined);                    // TFTS_FX is not defined for this build
    assert.ok('DIM_WITH_TFT_BACKLIGHT_PIN' in model.defines);
});

test('preprocessor', () => {
    const d = new Map([['A', '1'], ['N', '3']]);
    const src = ['#if defined(A) && N > 2', 'yes1', '#else', 'no1', '#endif', '#ifdef B', 'no2', '#elif defined A', 'yes2', '#endif'].join('\n');
    assert.deepEqual(preprocess(src, d).split('\n').filter(Boolean), ['yes1', 'yes2']);
});
