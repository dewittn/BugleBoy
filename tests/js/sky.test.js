import assert from 'node:assert/strict';
import test from 'node:test';
import { frameColors, skyColors } from '../../app/static/js/sky.js';

const WHITE = 'rgb(255,255,255)';

test('ink flips between day and night', () => {
  assert.notEqual(skyColors(780).ink, WHITE);
  assert.equal(skyColors(1320).ink, WHITE);
  assert.equal(skyColors(1439.9).ink, WHITE);
  assert.equal(skyColors(0).ink, WHITE);
});

test('the frame goes gray when bugles are off', () => {
  assert.equal(frameColors(1320, true)['--bg'], 'rgb(190,194,204)');
  assert.notEqual(frameColors(1320, false)['--bg'], 'rgb(190,194,204)');
});
