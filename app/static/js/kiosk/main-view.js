import { nowMinutes } from '../clock.js';
import { escapeHtml } from '../html.js';
import { nextCall } from '../schedule.js';
import { skyStyle } from '../sky.js';
import { formatLength, formatTime, formatTimeWithPeriod } from '../time.js';
import { callsInUse, state } from './state.js';

const MIN_LIST_ROWS = 12;
const SOUNDS_THAT_FIT = 7;

const notice = (title, detail) => `<div class="next alert"><div><b>${title}</b><small>${escapeHtml(detail)}</small></div></div>`;

function banner() {
  const { enabled, playing, problem } = state.status;
  if (!state.isOnline) return notice('BugleBoy isn’t responding', 'Calls may not play until it’s back');
  if (playing) {
    return `<div class="next"><div><b>Playing ${escapeHtml(state.sounds[playing.sound]?.label ?? playing.sound)}</b></div>
      <p class="far" data-tick="left"></p><i class="progress"></i></div>`;
  }
  if (!enabled) return notice('Bugles are off', 'Scheduled calls won’t play');
  if (problem) return notice('The schedule can’t be read', problem);

  const next = nextCall(callsInUse(), nowMinutes());
  if (!next) return `<div class="next"><div><b>No calls in ${escapeHtml(state.status.inUse ?? 'this schedule')}</b></div></div>`;
  const label = state.sounds[next.call.sound]?.label ?? next.call.sound;
  return `<div class="next upcoming"><div><b>${escapeHtml(next.call.name)}</b>
    <small>${next.isTomorrow ? 'Tomorrow, ' : ''}${formatTimeWithPeriod(next.call.minutes)}, ${escapeHtml(label)}</small></div>
    <p class="far">in <span data-tick="wait"></span></p></div>`;
}

export const callRow = (call) => `<span class="time">${formatTime(call.minutes)}</span><span class="name">${escapeHtml(call.name)}</span>`;

function callList() {
  const calls = callsInUse();
  const next = nextCall(calls, nowMinutes());
  const rows = Math.max(MIN_LIST_ROWS, Math.ceil(calls.length / 2));
  const items = calls.map((call, i) => `<li class="${i === next.index ? 'is-next' : ''}" style="${skyStyle(call.minutes)}">${callRow(call)}</li>`);
  return `<ol class="list" style="grid-template-rows:repeat(${rows},1fr)">${items.join('')}</ol>`;
}

function soundButtons() {
  const playing = state.status.playing?.sound;
  const keys = Object.keys(state.sounds).filter((key) => state.sounds[key].onTouchscreen);
  const buttons = keys.map((key) => `<button data-action="play" data-value="${escapeHtml(key)}" class="${key === playing ? 'playing' : ''}">
    ${escapeHtml(state.sounds[key].label)}<small>${formatLength(state.sounds[key].duration)}</small></button>`).join('');
  const stop = `<button class="stop" data-action="stop" ${playing ? '' : 'disabled'}>Stop</button>`;
  if (keys.length <= SOUNDS_THAT_FIT) return `<div class="sounds">${buttons}${stop}</div>`;
  return `<div class="sounds-with-stop"><div class="sounds many" data-scroll>${buttons}</div>${stop}</div>`;
}

export function mainView() {
  const { enabled } = state.status;
  return `<main class="split"><section class="sched">${banner()}${callList()}</section>
    <section class="controls">
      <div class="switch" role="group" aria-label="Scheduled bugles">
        <button data-action="on" aria-pressed="${enabled}">Bugles on</button>
        <button data-action="off" aria-pressed="${!enabled}">Bugles off</button></div>
      ${soundButtons()}
      <div class="system"><button data-action="restart">Restart</button><button data-action="shutdown">Power off</button></div>
    </section></main>`;
}
