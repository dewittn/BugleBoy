import assert from 'node:assert/strict';
import test from 'node:test';
import { ScheduleStore } from '../../app/static/js/advanced/store.js';

const CAMP = [{ name: 'Reveille', minutes: 420, sound: 'Reveille' }, { name: 'Taps', minutes: 1320, sound: 'Taps' }];

function openStore() {
  const store = new ScheduleStore(() => {});
  store.load({ Camp: { calls: CAMP, revision: 'r1' }, Old: { calls: [], revision: 'r2' } }, 'Camp');
  return store;
}
const idOf = (store, name) => store.calls.find((call) => call.name === name).id;

test('edits re-sort, mark the schedule changed, and undo', () => {
  const store = openStore();
  store.updateCall(idOf(store, 'Reveille'), { minutes: 1330 });
  assert.deepEqual(store.calls.map((call) => call.name), ['Taps', 'Reveille']);
  assert.deepEqual(store.changedNames, ['Camp']);
  store.undo();
  assert.equal(store.isDirty, false);
  store.redo();
  assert.equal(store.isDirty, true);
});

test('moving a group stops at the end of the day', () => {
  const store = openStore();
  store.move(new Set(store.calls.map((call) => call.id)), 500);
  assert.deepEqual(store.calls.map((call) => call.minutes), [539, 1439]);
});

test('saving clears the change and keeps the new revision', () => {
  const store = openStore();
  store.addCall('Recall', 600);
  assert.match(store.problem, /needs a name/);
  store.updateCall(idOf(store, ''), { name: 'Swim' });
  store.markSaved('Camp', 'r3');
  assert.equal(store.isDirty, false);
  assert.equal(store.revisionOf('Camp'), 'r3');
});

test('copied and deleted schedules are tracked', () => {
  const store = openStore();
  store.addSchedule('2027', 'Camp');
  assert.equal(store.hasSchedule('2027'), true);
  assert.equal(store.revisionOf('2027'), null);
  store.removeSchedule('Old', 'Camp');
  assert.deepEqual([store.changedNames, store.deletedNames, store.current], [['2027'], ['Old'], 'Camp']);
  store.markDeleted('Old');
  assert.deepEqual(store.deletedNames, []);
});

test('removing calls clears them from the selection', () => {
  const store = openStore();
  const id = idOf(store, 'Taps');
  store.selected.add(id);
  store.removeCalls(new Set([id]));
  assert.equal(store.selected.size, 0);
  assert.equal(store.calls.length, 1);
});
