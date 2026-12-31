import { api, soundUrl } from '../api.js';
import { nowMinutes, syncClock } from '../clock.js';
import { ask, dialogForm, openDialog, showToast, whenClosed } from '../dialogs.js';
import { escapeHtml, plural } from '../html.js';
import { nextCall } from '../schedule.js';
import { THEMES, applyTheme, themeName } from '../themes.js';
import { formatTimeWithPeriod } from '../time.js';
import { DayStrip } from './day.js';
import { listen, showListening } from './listening.js';
import { SoundsPanel } from './sounds-panel.js';
import { ScheduleStore } from './store.js';
import { CallTable } from './table.js';

const POLL_MS = 5000;
const CLOCK_MS = 1000;
const DEFAULT_SHIFT = 15;
const MAX_SCHEDULE_NAME = 30;
const DEFAULT_SOUND = 'Assembly';

const find = (selector) => document.querySelector(selector);
const camp = { status: null, sounds: {}, schedules: {}, isOnline: true };
const store = new ScheduleStore(draw);
const campCalls = () => camp.schedules[camp.status.inUse]?.calls ?? [];

const table = new CallTable(find('table'), store, () => camp.sounds);
const day = new DayStrip(find('.day'), store, { onAdd: addCall, onSelect: selectPin });
const soundsPanel = new SoundsPanel(find('.sounds-panel'), {
  sounds: () => camp.sounds,
  campCalls,
  campSchedule: () => camp.status.inUse,
  reload: reloadSounds,
});

// --- Drawing ---

function drawTabs() {
  const { inUse } = camp.status;
  const tabs = store.names.map((name) => `<button class="tab" data-schedule="${escapeHtml(name)}" aria-pressed="${name === store.current}">
    ${escapeHtml(name)}${store.isChanged(name) ? ' (edited)' : ''}${name === inUse ? '<em>In use</em>' : ''}</button>`);
  const isInUse = store.current === inUse;
  const name = escapeHtml(store.current);
  const canUse = !store.problem && store.calls.length > 0;
  find('.files').innerHTML = `${tabs.join('')}<span class="gap"></span>
    ${isInUse ? '' : `<button data-action="use" ${canUse ? '' : 'disabled'}>Use ${name} at camp</button>`}
    <button data-action="copySchedule">Copy schedule</button><button class="quiet" data-action="newSchedule">New schedule</button>
    ${isInUse ? '' : '<button class="quiet danger" data-action="deleteSchedule">Delete schedule</button>'}`;
}

function drawTools() {
  const count = store.selected.size;
  const minutes = find('.shift')?.value ?? DEFAULT_SHIFT;
  const options = Object.entries(camp.sounds).map(([key, { label }]) => `<option value="${escapeHtml(key)}">${escapeHtml(label)}</option>`);
  find('.tools').innerHTML = count
    ? `<b>${count} selected</b><button data-action="earlier">Earlier</button>
      <input class="shift" type="number" min="1" max="600" value="${escapeHtml(minutes)}" aria-label="Minutes to move"><span>min</span>
      <button data-action="later">Later</button>
      <select data-change-sound aria-label="Change the bugle call"><option value="">Change call to…</option>${options.join('')}</select>
      <span class="gap"></span><button class="danger" data-action="deleteSelected">Delete</button><button class="quiet" data-action="clear">Clear</button>`
    : `<h2>${escapeHtml(store.current)}, ${plural(store.calls.length, 'call')}</h2><span class="gap"></span>
      <button class="primary" data-action="add">Add call</button>`;
  find('.hint').textContent = count
    ? 'Drag any selected call to move them all together. Arrow keys move them a minute, or five with Shift.'
    : 'Drag a call to move it, or double-click the day to add one.';
}

function drawBar() {
  find('.problem').textContent = store.problem;
  find('[data-action=save]').disabled = !store.isDirty || Boolean(store.problem);
  find('[data-action=undo]').disabled = !store.canUndo;
  find('[data-action=redo]').disabled = !store.canRedo;
}

function campSummary() {
  if (!camp.isOnline) return 'BugleBoy isn’t responding';
  const time = `${formatTimeWithPeriod(Math.floor(nowMinutes()))} at camp`;
  if (!camp.status.enabled) return `${time}, bugles are off`;
  if (camp.status.problem) return `${time}, but the schedule can’t be read`;
  const next = nextCall(campCalls(), nowMinutes());
  return next ? `${time}, next is ${next.call.name} at ${formatTimeWithPeriod(next.call.minutes)}` : time;
}

function drawClock() {
  const summary = find('.camp');
  summary.textContent = campSummary();
  summary.classList.toggle('alert', !camp.isOnline || !camp.status.enabled || Boolean(camp.status.problem));
  day.drawNow();
}

function drawThemeChoice() {
  const choices = Object.entries(THEMES).map(([name, { label }]) => `<option value="${name}">${label}</option>`);
  find('[name=theme]').innerHTML = choices.join('');
  find('[name=theme]').value = themeName();
}

function repaint() {
  find('[name=theme]').value = themeName();
  table.repaint();
  day.draw();
}

function draw() {
  drawBar();
  drawTabs();
  drawTools();
  table.draw();
  find('.no-calls').hidden = store.calls.length > 0;
  day.draw();
  drawClock();
  showListening();
}

// --- Server ---

function applyStatus(status) {
  camp.status = status;
  camp.isOnline = true;
  syncClock(status.seconds);
  if (applyTheme(status.theme)) repaint();
}

async function reloadSounds() {
  const { status, schedules, sounds } = await api.library();
  Object.assign(camp, { schedules, sounds });
  applyStatus(status);
  camp.loadedVersion = status.version;
  soundsPanel.draw();
  draw();
}

async function loadEverything() {
  await reloadSounds();
  store.load(camp.schedules, camp.status.inUse);
  draw();
}

async function poll() {
  try {
    applyStatus(await api.status());
    if (camp.status.version !== camp.loadedVersion && !store.isDirty) await loadEverything();
  } catch (error) {
    camp.isOnline = false;
  }
  drawClock();
  setTimeout(poll, POLL_MS);
}

async function resolveConflict(name) {
  const answer = await ask({
    title: `${name} was changed somewhere else`,
    body: 'Someone saved this schedule while you were editing it. You can replace their version with yours, or load theirs and lose your changes to every schedule.',
    yes: 'Keep mine',
    no: 'Load theirs',
  });
  if (answer === 'dismissed') return false;
  if (answer === 'no') {
    await loadEverything();
    return false;
  }
  const { schedules } = await api.library();
  const { revision } = await api.saveSchedule(name, store.schedules[name], schedules[name]?.revision ?? null);
  store.markSaved(name, revision);
  return true;
}

async function saveSchedule(name) {
  try {
    const { revision } = await api.saveSchedule(name, store.schedules[name], store.revisionOf(name));
    store.markSaved(name, revision);
    return true;
  } catch (error) {
    if (error.isConflict) return resolveConflict(name);
    throw error;
  }
}

async function saveEverything() {
  const { changedNames, deletedNames } = store;
  for (const name of changedNames) {
    if (!await saveSchedule(name)) return false;
  }
  for (const name of deletedNames) {
    await api.deleteSchedule(name);
    store.markDeleted(name);
  }
  await reloadSounds();
  return true;
}

async function save() {
  try {
    if (await saveEverything()) showToast('Saved');
  } catch (error) {
    showToast(error.message);
  }
  draw();
}

// --- Actions ---

function addCall(minutes) {
  const sound = camp.sounds[DEFAULT_SOUND] ? DEFAULT_SOUND : Object.keys(camp.sounds)[0];
  table.focusName(store.addCall(sound, minutes).id);
}

function selectPin(id, isExtending) {
  const wasSelected = store.selected.has(id);
  const isOnlyOne = store.selected.size === 1;
  if (!isExtending) store.selected.clear();
  if (isExtending && wasSelected) store.selected.delete(id);
  else if (isExtending || !wasSelected || !isOnlyOne) store.selected.add(id);
  draw();
  if (store.selected.has(id)) table.reveal(id);
}

function deleteCalls(ids) {
  const isOne = ids.size === 1;
  store.removeCalls(ids);
  showToast(`Deleted ${plural(ids.size, 'call')}. Undo brings ${isOne ? 'it' : 'them'} back.`);
}

async function nameSchedule(title, yes, value) {
  const body = `<h1>${escapeHtml(title)}</h1><label>Name <input name="name" required maxlength="${MAX_SCHEDULE_NAME}" value="${escapeHtml(value)}" autofocus></label>`;
  const { answer, fields } = await whenClosed(openDialog(dialogForm(body, { yes }), 'ask'));
  const name = fields.get('name').trim();
  if (answer !== 'yes' || !name) return null;
  if (!store.hasSchedule(name)) return name;
  showToast(`There’s already a schedule called ${name}`);
  return null;
}

async function useCurrentSchedule() {
  const name = store.current;
  const savesFirst = store.isChanged(name) ? ' Your changes to it will be saved first.' : '';
  const body = `BugleBoy will play ${name} instead of ${camp.status.inUse} straight away.${savesFirst}`;
  if (await ask({ title: `Use ${name} at camp?`, body, yes: `Use ${name}` }) !== 'yes') return;
  try {
    if (store.isChanged(name) && !await saveSchedule(name)) return;
    await api.useSchedule(name);
    await reloadSounds();
    showToast(`Camp now follows ${name}`);
  } catch (error) {
    showToast(error.message);
  }
}

async function changeTheme(name) {
  try {
    applyStatus(await api.setTheme(name));
  } catch (error) {
    find('[name=theme]').value = themeName();
    showToast(error.message);
  }
}

const shiftBy = (direction) => store.move(store.selected, direction * Math.abs(Number(find('.shift').value) || 0));

const actions = {
  undo: () => store.undo(),
  redo: () => store.redo(),
  save,
  simple: () => { window.location.href = '/'; },
  add: () => addCall(),
  earlier: () => shiftBy(-1),
  later: () => shiftBy(1),
  clear: () => { store.selected.clear(); draw(); },
  deleteSelected: () => deleteCalls(new Set(store.selected)),
  deleteOne: (button) => deleteCalls(new Set([Number(button.closest('tr').dataset.id)])),
  use: useCurrentSchedule,
  copySchedule: async () => {
    const from = store.current;
    const name = await nameSchedule(`Copy ${from}`, 'Copy schedule', `${from} copy`);
    if (name) store.addSchedule(name, from);
  },
  newSchedule: async () => {
    const name = await nameSchedule('New schedule', 'Create schedule', '');
    if (name) store.addSchedule(name);
  },
  deleteSchedule: async () => {
    const name = store.current;
    const body = `Its ${plural(store.calls.length, 'call')} will be removed when you save.`;
    const answer = await ask({ title: `Delete ${name}?`, body, yes: 'Delete schedule', no: 'Keep it', isDangerous: true });
    if (answer === 'yes') store.removeSchedule(name, camp.status.inUse);
  },
};

// --- Events ---

function listenToSound({ listen: key, soundKey }) {
  const sound = camp.sounds[soundKey];
  listen({ key, wave: soundKey, url: soundUrl(soundKey, sound), duration: sound.duration });
}

function handleClick(event) {
  const button = event.target.closest('button');
  if (!button || button.closest('dialog')) return;
  if (button.dataset.action) actions[button.dataset.action](button);
  if (button.dataset.schedule) store.show(button.dataset.schedule);
  if (button.dataset.soundKey) listenToSound(button.dataset);
}

const selectionKeys = {
  ArrowLeft: (step) => store.move(store.selected, -step),
  ArrowRight: (step) => store.move(store.selected, step),
  Delete: () => actions.deleteSelected(),
  Backspace: () => actions.deleteSelected(),
  Escape: () => actions.clear(),
};

function handleShortcut(event, isTyping) {
  const key = event.key.toLowerCase();
  if (key === 's') {
    event.preventDefault();
    if (isTyping) event.target.blur();
    if (!find('[data-action=save]').disabled) save();
  }
  if (key !== 'z' || isTyping) return;
  event.preventDefault();
  if (event.shiftKey) store.redo();
  else store.undo();
}

function handleKey(event) {
  if (find('dialog[open]')) return;
  const isTyping = event.target.matches('input:not([type=checkbox]), select');
  if (event.metaKey || event.ctrlKey) {
    handleShortcut(event, isTyping);
    return;
  }
  const action = selectionKeys[event.key];
  if (isTyping || !store.selected.size || !action) return;
  event.preventDefault();
  action(event.shiftKey ? 5 : 1);
}

function highlightFromRow(event, isOn) {
  const row = event.target.closest('tbody tr');
  if (row) day.highlight(row.dataset.id, isOn);
}

function wire() {
  document.addEventListener('click', handleClick);
  document.addEventListener('keydown', handleKey);
  document.addEventListener('selection', draw);
  document.addEventListener('change', (event) => {
    if (event.target.matches('[data-change-sound]') && event.target.value) store.updateSelected({ sound: event.target.value });
  });
  find('[name=theme]').addEventListener('change', (event) => changeTheme(event.target.value));
  document.addEventListener('mouseover', (event) => highlightFromRow(event, true));
  document.addEventListener('mouseout', (event) => highlightFromRow(event, false));
  window.addEventListener('beforeunload', (event) => { if (store.isDirty) event.preventDefault(); });
}

async function start() {
  try {
    await loadEverything();
  } catch (error) {
    showToast(`${error.message}. Trying again…`);
    setTimeout(start, POLL_MS);
    return;
  }
  wire();
  setInterval(drawClock, CLOCK_MS);
  setTimeout(poll, POLL_MS);
}

applyTheme(document.documentElement.dataset.theme);
drawThemeChoice();
start();
