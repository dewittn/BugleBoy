import { api } from '../api.js';
import { nowMinutes, nowSeconds, syncClock } from '../clock.js';
import { nextCall } from '../schedule.js';
import { frameColors } from '../sky.js';
import { applyTheme } from '../themes.js';
import { formatLength, formatTime, formatWait, padTwo, periodOf } from '../time.js';
import { editView, timeReadout } from './edit-view.js';
import { mainView } from './main-view.js';
import { callsInUse, clearDraft, draftIsDirty, selectCall, state } from './state.js';
import { tapeIsDragging, wireTape } from './tape.js';

const FAILURES_BEFORE_OFFLINE = 3;

const root = document.getElementById('app');
let isPressing = false;
let hasPendingRender = false;
let playingSince = 0;
let lastMinute = null;
let failures = 0;

// --- Drawing ---

function header() {
  const isEditing = state.view === 'edit';
  return `<header><p class="clock"><b data-tick="clock"></b><span data-tick="seconds"></span></p>
    <p class="title">${isEditing ? 'Edit schedule' : 'BugleBoy'}</p>
    <div class="nav">${isEditing ? '<button class="outlined" data-action="theme">Theme</button><button class="outlined" data-action="advanced">Advanced</button>' : ''}
      <button data-action="${isEditing ? 'done' : 'edit'}">${isEditing ? 'Done' : 'Edit schedule'}</button></div></header>`;
}

function paintFrame() {
  const isOvercast = state.view === 'main' && (!state.status.enabled || !state.isOnline);
  Object.entries(frameColors(nowMinutes(), isOvercast))
    .forEach(([name, value]) => document.documentElement.style.setProperty(name, value));
  root.className = `${state.view}${isOvercast ? ' muted' : ''}`;
}

const scrollPositions = () => [...root.querySelectorAll('[data-scroll]')].map(({ scrollTop, scrollLeft }) => ({ scrollTop, scrollLeft }));

function revealChosenSound() {
  const choices = root.querySelector('.choose.many');
  const chosen = choices?.querySelector('[aria-pressed="true"]');
  if (!chosen) return;
  const left = chosen.offsetLeft - choices.offsetLeft;
  const isHidden = left < choices.scrollLeft || left + chosen.offsetWidth > choices.scrollLeft + choices.clientWidth;
  if (isHidden) choices.scrollLeft = left - (choices.clientWidth - chosen.offsetWidth) / 2;
}

function restoreScroll(positions, centerSelection) {
  root.querySelectorAll('[data-scroll]').forEach((element, i) => Object.assign(element, positions[i]));
  revealChosenSound();
  const rows = root.querySelector('.rows');
  const current = rows?.querySelector('[aria-current]');
  if (!current) return;
  const top = current.parentElement.offsetTop - rows.offsetTop;
  const isHidden = top < rows.scrollTop || top + current.offsetHeight > rows.scrollTop + rows.clientHeight;
  if (centerSelection || isHidden) rows.scrollTop = top - (rows.clientHeight - current.offsetHeight) / 2;
}

export function render({ centerSelection = false } = {}) {
  hasPendingRender = false;
  const positions = scrollPositions();
  paintFrame();
  root.innerHTML = header() + (state.view === 'edit' ? editView() : mainView());
  restoreScroll(centerSelection ? [] : positions, centerSelection);
  wireTape(root, {
    onPreview: (minutes) => { root.querySelector('.fine b').innerHTML = timeReadout(minutes); },
    onChange: render,
  });
  tick();
}

function renderWhenIdle() {
  if (isPressing || tapeIsDragging()) {
    hasPendingRender = true;
    return;
  }
  render();
}

// --- Clock ---

function setTick(name, text) {
  root.querySelectorAll(`[data-tick="${name}"]`).forEach((element) => {
    if (element.textContent !== text) element.textContent = text;
  });
}

function tickPlaying() {
  const { playing } = state.status;
  if (!playing) return;
  const elapsed = (performance.now() - playingSince) / 1000;
  if (playing.duration === null) return;
  root.style.setProperty('--played', Math.min(1, elapsed / playing.duration).toFixed(4));
  setTick('left', formatLength(playing.duration - elapsed));
}

export function tick() {
  const seconds = nowSeconds();
  const minute = Math.floor(seconds / 60);
  setTick('clock', formatTime(minute));
  setTick('seconds', `:${padTwo(seconds % 60)} ${periodOf(minute)}`);
  const next = nextCall(callsInUse(), nowMinutes());
  if (next) setTick('wait', formatWait(next.wait));
  tickPlaying();
  if (minute === lastMinute) return;
  lastMinute = minute;
  if (state.view === 'main') renderWhenIdle();
}

// --- Server ---

export function applyStatus(status) {
  const previous = state.status;
  const wasOffline = !state.isOnline;
  failures = 0;
  state.isOnline = true;
  state.status = status;
  syncClock(status.seconds);
  if (status.playing) playingSince = performance.now() - status.playing.elapsed * 1000;
  const isRepainted = applyTheme(status.theme);
  const isChanged = ['enabled', 'inUse', 'problem'].some((field) => previous[field] !== status[field])
    || previous.playing?.sound !== status.playing?.sound;
  if (isChanged || isRepainted || wasOffline) renderWhenIdle();
}

export async function loadLibrary() {
  const { status, schedules, sounds } = await api.library();
  const keepsDraft = draftIsDirty();
  if (!keepsDraft) Object.assign(state, { schedules, sounds });
  state.loadedVersion = keepsDraft ? state.loadedVersion : status.version;
  if (state.view === 'edit' && !state.schedules[state.editing]) state.editing = status.inUse;
  if (!keepsDraft && state.draft) selectCall(state.selected);
  if (!state.draft) clearDraft();
  applyStatus(status);
  renderWhenIdle();
}

export async function poll() {
  try {
    const status = await api.status();
    applyStatus(status);
    if (status.version !== state.loadedVersion && !draftIsDirty()) await loadLibrary();
  } catch (error) {
    failures += 1;
    if (failures !== FAILURES_BEFORE_OFFLINE) return;
    state.isOnline = false;
    renderWhenIdle();
  }
}

export function wireScreen() {
  const release = () => {
    isPressing = false;
    if (hasPendingRender) setTimeout(renderWhenIdle);
  };
  document.addEventListener('pointerdown', () => { isPressing = true; });
  document.addEventListener('pointerup', release);
  document.addEventListener('pointercancel', release);
  document.addEventListener('contextmenu', (event) => event.preventDefault());
}
