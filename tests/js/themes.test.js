import assert from 'node:assert/strict';
import { afterEach, test } from 'node:test';
import { dayGradient, frameColors, skyColors } from '../../app/static/js/sky.js';
import { THEMES, setTheme, themeName } from '../../app/static/js/themes.js';

const READABLE = 4.5;
const DAYLIGHT_AT_SUNSET = 4.1;
const MINUTES = Array.from({ length: 1440 }, (_, minute) => minute);
const NAMES = Object.keys(THEMES);

const channels = (color) => (color.startsWith('#')
  ? [1, 3, 5].map((start) => parseInt(color.slice(start, start + 2), 16))
  : color.match(/\d+/g).map(Number));

function luminance(color) {
  const [red, green, blue] = channels(color).map((channel) => {
    const share = channel / 255;
    return share <= 0.03928 ? share / 12.92 : ((share + 0.055) / 1.055) ** 2.4;
  });
  return 0.2126 * red + 0.7152 * green + 0.0722 * blue;
}

function contrast(a, b) {
  const [lighter, darker] = [luminance(a), luminance(b)].sort((x, y) => y - x);
  return (lighter + 0.05) / (darker + 0.05);
}

afterEach(() => setTheme('daylight'));

NAMES.forEach((name) => {
  test(`${name}: call names are readable at every minute`, () => {
    setTheme(name);
    const minimum = name === 'daylight' ? DAYLIGHT_AT_SUNSET : READABLE;
    MINUTES.forEach((minute) => {
      const { sky, ink } = skyColors(minute);
      assert.ok(contrast(sky, ink) >= minimum, `${ink} on ${sky} at minute ${minute}`);
    });
  });

  test(`${name}: the touchscreen is readable with bugles on and off`, () => {
    setTheme(name);
    const minimum = name === 'daylight' ? DAYLIGHT_AT_SUNSET : READABLE;
    [true, false].forEach((isOvercast) => MINUTES.forEach((minute) => {
      const colors = frameColors(minute, isOvercast);
      [['--bg', '--ink'], ['--surface', '--on-surface'], ['--banner', '--on-banner']].forEach(([back, text]) => {
        assert.ok(contrast(colors[back], colors[text]) >= minimum, `${text} on ${back} at minute ${minute}`);
      });
    }));
  });
});

test('setting a theme reports whether it changed', () => {
  assert.equal(setTheme('classic'), true);
  assert.equal(setTheme('classic'), false);
  assert.equal(themeName(), 'classic');
});

test('an unknown theme leaves the current one alone', () => {
  setTheme('classic');
  assert.equal(setTheme('plaid'), false);
  assert.equal(setTheme(undefined), false);
  assert.equal(themeName(), 'classic');
});

['ymca', 'classic'].forEach((name) => test(`${name}: the frame changes when bugles are off`, () => {
  setTheme(name);
  [720, 1300].forEach((minute) => assert.notEqual(frameColors(minute, true)['--bg'], frameColors(minute, false)['--bg']));
}));

test('modern YMCA turns dark for the night', () => {
  setTheme('ymca');
  assert.equal(frameColors(359, false)['--bg'], '#431f6d');
  assert.equal(frameColors(360, false)['--bg'], '#ffffff');
  assert.equal(frameColors(1229, false)['--bg'], '#ffffff');
  assert.equal(frameColors(1230, false)['--bg'], '#431f6d');
});

test('a theme sample runs from midnight to midnight', () => {
  const gradient = dayGradient(THEMES.classic);
  assert.ok(gradient.startsWith('linear-gradient(90deg,rgb(36,85,57) 0.00%'));
  assert.ok(gradient.endsWith('rgb(36,85,57) 100.00%)'));
});
