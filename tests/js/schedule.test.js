import assert from 'node:assert/strict';
import test from 'node:test';
import { clashingCalls, freeMinuteFrom, nextCall, overrunWarning, scheduleProblem } from '../../app/static/js/schedule.js';

const REVEILLE = { name: 'Reveille', minutes: 420, sound: 'Reveille' };
const TAPS = { name: 'Taps', minutes: 1320, sound: 'Taps' };

test('next call rolls over to tomorrow', () => {
  assert.equal(nextCall([REVEILLE, TAPS], 430).call, TAPS);
  const tomorrow = nextCall([REVEILLE, TAPS], 1330);
  assert.deepEqual([tomorrow.call, tomorrow.isTomorrow, tomorrow.wait], [REVEILLE, true, 530]);
  assert.equal(nextCall([], 0), null);
});

test('problems that block saving', () => {
  const flag = { ...TAPS, name: 'Flag', minutes: 420 };
  assert.deepEqual(clashingCalls([REVEILLE, flag, TAPS]), [REVEILLE, flag]);
  assert.match(scheduleProblem('Camp', [REVEILLE, flag]), /more than one call at 7:00 AM/);
  assert.match(scheduleProblem('Camp', [{ ...TAPS, name: ' ' }]), /needs a name/);
  assert.equal(scheduleProblem('Camp', [REVEILLE, TAPS]), '');
});

test('free minute skips taken times', () => {
  assert.equal(freeMinuteFrom([REVEILLE], 420, 5), 425);
  assert.equal(freeMinuteFrom([{ minutes: 1439 }], 1439, 1), 0);
});

test('overrun warns only when the next call would be cut into', () => {
  const soon = { name: 'Flag', minutes: 421, sound: 'Taps' };
  assert.match(overrunWarning([REVEILLE, soon], 'Reveille', 75), /Reveille would still be playing when Flag starts/);
  assert.equal(overrunWarning([REVEILLE, soon], 'Reveille', 50), '');
  assert.equal(overrunWarning([REVEILLE, { ...soon, minutes: 420 }], 'Reveille', 75), '');
});
