import { api, soundUrl } from '../api.js';
import { nowMinutes } from '../clock.js';
import { ask, openDialog, showToast } from '../dialogs.js';
import { escapeHtml, plural } from '../html.js';
import { nextCall } from '../schedule.js';
import { formatTimeWithPeriod } from '../time.js';
import { typeText } from './keyboard.js';
import { applyStatus, loadLibrary, render } from './screen.js';
import {
  callsInUse, callsWithDraft, clearDraft, draftIsDirty, draftProblem, editedCalls, isNewCall, moveDraft,
  selectCall, startNewCall, state,
} from './state.js';
import { openThemePicker } from './theme-picker.js';

const MAX_SCHEDULE_NAME = 30;
const { touchscreen, address } = document.body.dataset;
const isTouchscreen = touchscreen === 'true';
const remoteAudio = new Audio();

async function command(request) {
  try {
    const result = await request;
    applyStatus(result.status ?? result);
    return result;
  } catch (error) {
    showToast(error.message);
    return null;
  }
}

// --- Saving ---

async function saveCalls(calls) {
  const schedule = state.schedules[state.editing];
  try {
    const { revision, status } = await api.saveSchedule(state.editing, calls, schedule.revision);
    state.schedules[state.editing] = { ...schedule, calls, revision };
    applyStatus(status);
    return true;
  } catch (error) {
    showToast(error.isConflict ? `${error.message}. Your change wasn’t saved.` : error.message);
    if (error.isConflict) {
      clearDraft();
      await loadLibrary();
    }
    return false;
  }
}

async function saveDraft() {
  const calls = callsWithDraft();
  const { name, minutes } = state.draft;
  if (!await saveCalls(calls)) return false;
  selectCall(calls.findIndex((call) => call.minutes === minutes));
  showToast(`Saved ${name.trim()} at ${formatTimeWithPeriod(minutes)}`);
  return true;
}

async function canLeaveDraft() {
  if (!draftIsDirty()) return true;
  const answer = await ask({
    title: 'Save your changes?',
    body: `${state.draft.name || 'New call'} has changes you haven’t saved.`,
    yes: 'Save changes',
    no: 'Discard',
  });
  if (answer === 'dismissed') return false;
  if (answer === 'no') return true;
  if (!draftProblem()) return saveDraft();
  showToast(draftProblem());
  return false;
}

async function removeCall() {
  if (isNewCall()) {
    selectCall(0);
    return render();
  }
  const { name, minutes } = editedCalls()[state.selected];
  const answer = await ask({
    title: `Delete ${name}?`,
    body: `The ${formatTimeWithPeriod(minutes)} call will be removed from ${state.editing}.`,
    yes: 'Delete call',
    no: 'Keep it',
    isDangerous: true,
  });
  if (answer !== 'yes') return undefined;
  const remaining = editedCalls().filter((call, i) => i !== state.selected);
  if (!await saveCalls(remaining)) return render();
  selectCall(Math.min(state.selected, remaining.length - 1));
  showToast(`Deleted ${name}`);
  return render();
}

// --- Schedules ---

function edit(name) {
  state.editing = name;
  selectCall(0);
  render({ centerSelection: true });
}

async function createSchedule() {
  const name = await typeText({ title: 'Schedule name', maxLength: MAX_SCHEDULE_NAME });
  if (!name) return;
  if (!await command(api.saveSchedule(name, [], null))) return;
  await loadLibrary();
  edit(name);
}

async function useSchedule(name) {
  if (await command(api.useSchedule(name))) showToast(`Now playing calls from ${name}`);
}

function chooseSchedule() {
  const rows = Object.entries(state.schedules).map(([name, { calls, problem }]) => `<li class="${name === state.editing ? 'current' : ''}">
    <button data-open="${escapeHtml(name)}" ${problem ? 'disabled' : ''}><b>${escapeHtml(name)}</b><span>${problem ? 'Can’t be read' : plural(calls.length, 'call')}</span></button>
    ${name === state.status.inUse ? '<em>In use</em>' : `<button data-use="${escapeHtml(name)}" ${problem ? 'disabled' : ''}>Use this</button>`}</li>`);
  const dialog = openDialog(`<h1>Schedules</h1><ul>${rows.join('')}</ul>
    <div class="row"><button data-new="true">New schedule</button><button class="primary" autofocus>Close</button></div>`, 'schedules');
  dialog.addEventListener('click', (event) => {
    const button = event.target.closest('button');
    if (!button) return;
    dialog.close();
    if (button.dataset.open) edit(button.dataset.open);
    if (button.dataset.use) useSchedule(button.dataset.use);
    if (button.dataset.new) createSchedule();
  });
}

function openAdvanced() {
  if (!isTouchscreen) {
    window.location.href = '/advanced';
    return;
  }
  openDialog(`<h1>Advanced editor</h1><p>It needs a computer. On one connected to Tailscale, open this address:</p>
    <p class="address">${escapeHtml(address)}/advanced</p><p>There you can edit the whole day at once and replace the bugle sounds.</p>
    <form method="dialog" class="row single"><button class="primary" autofocus>Close</button></form>`, 'ask advanced');
}

// --- Buttons ---

function listen() {
  const { sound } = state.draft;
  if (isTouchscreen) return command(state.status.playing ? api.stop() : api.play(sound));
  remoteAudio.src = soundUrl(sound, state.sounds[sound]);
  return remoteAudio.play().catch(() => showToast('This browser couldn’t play that sound'));
}

async function nameDraft() {
  const sameSound = Object.values(state.schedules).flatMap(({ calls }) => calls).filter((call) => call.sound === state.draft.sound);
  const suggestions = [...new Set(sameSound.map((call) => call.name))];
  const name = await typeText({ title: 'Name', value: state.draft.name, suggestions });
  if (name === null) return;
  state.draft.name = name;
  render();
}

async function system(action, question) {
  if (await ask(question) !== 'yes') return;
  try {
    await api.system(action);
    showToast(action === 'restart' ? 'Restarting…' : 'Powering off…');
  } catch (error) {
    showToast(error.message);
  }
}

const ifDraftCanLeave = (action) => async (value) => { if (await canLeaveDraft()) action(value); };

const actions = {
  edit: () => {
    state.view = 'edit';
    state.editing = state.status.inUse;
    selectCall(nextCall(callsInUse(), nowMinutes())?.index);
    render({ centerSelection: true });
  },
  done: ifDraftCanLeave(() => {
    state.view = 'main';
    clearDraft();
    render();
  }),
  advanced: ifDraftCanLeave(openAdvanced),
  theme: () => openThemePicker((name) => command(api.setTheme(name))),
  schedules: ifDraftCanLeave(chooseSchedule),
  pick: ifDraftCanLeave((index) => { selectCall(Number(index)); render(); }),
  add: ifDraftCanLeave(() => { startNewCall(nowMinutes()); render(); }),
  on: () => command(api.setEnabled(true)),
  off: () => command(api.setEnabled(false)),
  play: (sound) => command(state.status.playing?.sound === sound ? api.stop() : api.play(sound)),
  stop: () => command(api.stop()),
  restart: () => system('restart', {
    title: 'Restart BugleBoy?', body: 'No calls will play until it’s back, in about a minute.', yes: 'Restart',
  }),
  shutdown: () => system('shutdown', {
    title: 'Power off BugleBoy?', body: 'No calls will play until someone turns it back on by hand.', yes: 'Power off', isDangerous: true,
  }),
  name: nameDraft,
  nudge: (minutes) => { moveDraft(Number(minutes)); render(); },
  sound: (sound) => { state.draft.sound = sound; render(); },
  listen,
  remove: removeCall,
  save: async () => { await saveDraft(); render(); },
};

export function wireActions() {
  document.addEventListener('click', (event) => {
    const button = event.target.closest('[data-action]');
    if (button) actions[button.dataset.action](button.dataset.value);
  });
}
