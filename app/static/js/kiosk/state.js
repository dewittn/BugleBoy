import { freeMinuteFrom } from '../schedule.js';
import { formatTimeWithPeriod, wrapToDay } from '../time.js';

const NEW_CALL = -1;
const MINUTE_STEP = 5;
const DEFAULT_SOUND = 'Assembly';

export const state = {
  view: 'main',
  isOnline: true,
  status: { enabled: true, inUse: null, playing: null, problem: null, version: null },
  schedules: {},
  sounds: {},
  editing: null,
  selected: null,
  draft: null,
};

export const callsInUse = () => state.schedules[state.status.inUse]?.calls ?? [];
export const editedCalls = () => state.schedules[state.editing]?.calls ?? [];
export const isNewCall = () => state.selected === NEW_CALL;

export function touchscreenSounds() {
  const wanted = new Set([state.draft?.sound, ...editedCalls().map((call) => call.sound)]);
  return Object.keys(state.sounds).filter((key) => state.sounds[key].onTouchscreen || wanted.has(key));
}

export function clearDraft() {
  state.selected = null;
  state.draft = null;
}

export function selectCall(index) {
  const call = editedCalls()[index];
  if (!call) return clearDraft();
  state.selected = index;
  state.draft = { ...call };
  return undefined;
}

export function startNewCall(nowMinutes) {
  const rounded = Math.ceil(nowMinutes / MINUTE_STEP) * MINUTE_STEP;
  const sound = state.sounds[DEFAULT_SOUND] ? DEFAULT_SOUND : Object.keys(state.sounds)[0];
  state.selected = NEW_CALL;
  state.draft = { name: '', minutes: freeMinuteFrom(editedCalls(), rounded, MINUTE_STEP), sound };
}

export function moveDraft(minutes) {
  state.draft.minutes = wrapToDay(state.draft.minutes + minutes);
}

export function draftIsDirty() {
  if (!state.draft) return false;
  if (isNewCall()) return true;
  const original = editedCalls()[state.selected];
  return ['name', 'minutes', 'sound'].some((field) => original[field] !== state.draft[field]);
}

export function draftProblem() {
  if (!state.draft) return '';
  if (!state.draft.name.trim()) return 'Give this call a name';
  const clash = editedCalls().find((call, i) => i !== state.selected && call.minutes === state.draft.minutes);
  return clash ? `${clash.name} is already at ${formatTimeWithPeriod(clash.minutes)}` : '';
}

export function callsWithDraft() {
  const draft = { ...state.draft, name: state.draft.name.trim() };
  const others = editedCalls().filter((call, i) => i !== state.selected);
  return [...others, draft].sort((a, b) => a.minutes - b.minutes);
}
