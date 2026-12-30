import assert from 'node:assert/strict';
import test from 'node:test';
import { formatLength, formatTimeWithPeriod, formatWait, parseTypedTime, wrapToDay } from '../../app/static/js/time.js';

const MORNING = 420;
const EVENING = 1140;

test('typed times', () => {
  const cases = [
    ['7:15', MORNING, 435], ['7:15', EVENING, 1155], ['715p', MORNING, 1155], ['7', EVENING, 1140], ['12:30 am', EVENING, 30],
    ['12', EVENING, 720], ['19:15', MORNING, 1155], ['07:15', EVENING, 435], ['0', MORNING, 0],
    ['25:00', MORNING, null], ['7:75', MORNING, null], ['13 pm', MORNING, null], ['soon', MORNING, null], ['', MORNING, null],
  ];
  cases.forEach(([text, previous, expected]) => assert.equal(parseTypedTime(text, previous), expected, text));
});

test('formatting', () => {
  assert.equal(formatTimeWithPeriod(0), '12:00 AM');
  assert.equal(formatTimeWithPeriod(1155), '7:15 PM');
  assert.equal(formatWait(0.2), '1 min');
  assert.equal(formatWait(120), '2 hr');
  assert.equal(formatWait(125), '2 hr 5 min');
  assert.equal(formatLength(60.9), '1:01');
  assert.equal(formatLength(null), '');
  assert.equal(wrapToDay(-5), 1435);
});
