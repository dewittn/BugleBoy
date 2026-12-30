import { byTime, comparable, freeMinuteFrom, scheduleProblem } from '../schedule.js';
import { MINUTES_PER_DAY, clampToDay } from '../time.js';

const HISTORY_LIMIT = 100;
const DEFAULT_START = 420;
const NEW_CALL_GAP = 5;

const copy = (value) => JSON.parse(JSON.stringify(value));

export class ScheduleStore {
  #nextId = 1;
  #saved = {};
  #revisions = {};
  #past = [];
  #future = [];
  #onChange;

  schedules = {};
  current = null;
  selected = new Set();

  constructor(onChange) {
    this.#onChange = onChange;
  }

  load(schedules, inUse) {
    this.schedules = Object.fromEntries(Object.entries(schedules).map(([name, { calls }]) => [name, this.#withIds(calls)]));
    this.#saved = copy(this.schedules);
    this.#revisions = Object.fromEntries(Object.entries(schedules).map(([name, { revision }]) => [name, revision]));
    if (!this.schedules[this.current]) this.current = inUse;
    this.#forgetHistory();
    this.selected.clear();
  }

  // --- Reading ---

  get calls() { return this.schedules[this.current] ?? []; }
  get names() { return Object.keys(this.schedules).sort((a, b) => a.localeCompare(b, undefined, { numeric: true })); }
  get canUndo() { return this.#past.length > 0; }
  get canRedo() { return this.#future.length > 0; }
  get isDirty() { return this.changedNames.length > 0 || this.deletedNames.length > 0; }
  get deletedNames() { return Object.keys(this.#saved).filter((name) => !this.schedules[name]); }
  get changedNames() { return this.names.filter((name) => this.isChanged(name)); }

  get problem() {
    return this.names.map((name) => scheduleProblem(name, this.schedules[name])).find(Boolean) ?? '';
  }

  isChanged(name) {
    const saved = this.#saved[name];
    return !saved || comparable(saved) !== comparable(this.schedules[name]);
  }

  revisionOf(name) { return this.#revisions[name] ?? null; }
  find(id) { return this.calls.find((call) => call.id === id); }
  hasSchedule(name) { return this.names.some((known) => known.toLowerCase() === name.toLowerCase()); }

  // --- Editing ---

  show(name) {
    this.current = name;
    this.selected.clear();
    this.#onChange();
  }

  updateCall(id, fields) {
    this.#edit(() => Object.assign(this.find(id), fields));
  }

  updateSelected(fields) {
    this.#edit(() => this.calls.filter((call) => this.selected.has(call.id)).forEach((call) => Object.assign(call, fields)));
  }

  furthestMove(ids, minutes) {
    const times = this.calls.filter((call) => ids.has(call.id)).map((call) => call.minutes);
    return Math.max(-Math.min(...times), Math.min(MINUTES_PER_DAY - 1 - Math.max(...times), minutes));
  }

  move(ids, minutes) {
    const shift = this.furthestMove(ids, minutes);
    if (!shift) return;
    this.#edit(() => this.calls.filter((call) => ids.has(call.id)).forEach((call) => { call.minutes += shift; }));
  }

  addCall(sound, minutes = this.#minuteAfterSelection()) {
    const call = { id: this.#newId(), name: '', minutes: freeMinuteFrom(this.calls, minutes, 1), sound };
    this.selected.clear();
    this.#edit(() => this.calls.push(call));
    return call;
  }

  removeCalls(ids) {
    this.#edit(() => {
      this.schedules[this.current] = this.calls.filter((call) => !ids.has(call.id));
      this.selected = new Set([...this.selected].filter((id) => !ids.has(id)));
    });
  }

  addSchedule(name, copyFrom) {
    this.selected.clear();
    this.#edit(() => {
      this.schedules[name] = copyFrom ? this.#withIds(copy(this.schedules[copyFrom])) : [];
      this.current = name;
    });
  }

  removeSchedule(name, showNext) {
    this.selected.clear();
    this.#edit(() => {
      delete this.schedules[name];
      this.current = showNext;
    });
  }

  // --- History ---

  undo() { this.#step(this.#past, this.#future); }
  redo() { this.#step(this.#future, this.#past); }

  markSaved(name, revision) {
    this.#saved[name] = copy(this.schedules[name]);
    this.#revisions[name] = revision;
  }

  markDeleted(name) {
    delete this.#saved[name];
    delete this.#revisions[name];
  }

  #edit(change) {
    this.#past.push(this.#snapshot());
    if (this.#past.length > HISTORY_LIMIT) this.#past.shift();
    this.#future = [];
    change();
    Object.values(this.schedules).forEach((calls) => calls.sort(byTime));
    this.#onChange();
  }

  #step(from, to) {
    if (!from.length) return;
    to.push(this.#snapshot());
    Object.assign(this, from.pop());
    this.selected = new Set([...this.selected].filter((id) => this.find(id)));
    this.#onChange();
  }

  #snapshot() { return { schedules: copy(this.schedules), current: this.current }; }

  #forgetHistory() {
    this.#past = [];
    this.#future = [];
  }

  #newId() {
    const id = this.#nextId;
    this.#nextId += 1;
    return id;
  }

  #withIds(calls) { return calls.map((call) => ({ ...call, id: this.#newId() })); }

  #minuteAfterSelection() {
    const after = this.calls.find((call) => this.selected.has(call.id)) ?? this.calls[this.calls.length - 1];
    return after ? clampToDay(after.minutes + NEW_CALL_GAP) : DEFAULT_START;
  }
}
