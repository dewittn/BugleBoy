import { escapeHtml } from '../html.js';
import { skyColors } from '../sky.js';
import { themeName } from '../themes.js';
import { MINUTES_PER_DAY, clampToDay, formatTime, formatTimeWithPeriod, wrapToDay } from '../time.js';
import { editedCalls, moveDraft, state } from './state.js';

const PIXELS_PER_MINUTE = 4;
const MARGIN_MINUTES = 180;
const BAND_MINUTES = 15;
const SNAP_MINUTES = 5;
const DRAG_THRESHOLD = 3;
const TICK_WIDTH = 2;
const LANE_HEIGHT = 29;
const LANE_COUNT = 3;
const LETTER_WIDTH = 8.4;
const FLAG_PADDING = 22;
const KEY_STEPS = { ArrowLeft: -1, ArrowRight: 1, PageDown: -60, PageUp: 60 };

let isDragging = false;
export const tapeIsDragging = () => isDragging;

const skyStrips = {};

function skyStrip() {
  const theme = themeName();
  if (!skyStrips[theme]) skyStrips[theme] = buildSkyStrip(theme);
  return skyStrips[theme];
}

function buildSkyStrip(theme) {
  const bandWidth = BAND_MINUTES * PIXELS_PER_MINUTE;
  const bands = [];
  const ticks = [];
  const hours = [];
  for (let t = -MARGIN_MINUTES; t < MINUTES_PER_DAY + MARGIN_MINUTES; t += BAND_MINUTES) {
    const { sky, ink } = skyColors(wrapToDay(t));
    const x = (t + MARGIN_MINUTES) * PIXELS_PER_MINUTE;
    bands.push(`${sky} ${x}px ${x + bandWidth}px`);
    ticks.push(`${ink} ${x}px ${x + TICK_WIDTH}px`, `transparent ${x + TICK_WIDTH}px ${x + bandWidth}px`);
    if (t % 60 === 0) hours.push(`<i class="hour" style="left:${t * PIXELS_PER_MINUTE}px;color:${ink}">${formatTime(wrapToDay(t))}</i>`);
  }
  const style = document.createElement('style');
  style.textContent = `[data-theme="${theme}"] .tape .sky{left:${-MARGIN_MINUTES * PIXELS_PER_MINUTE}px;
    width:${(MINUTES_PER_DAY + 2 * MARGIN_MINUTES) * PIXELS_PER_MINUTE}px;
    background:linear-gradient(90deg,${ticks.join()}) 0 100%/100% 12px no-repeat,linear-gradient(90deg,${bands.join()})}`;
  document.head.append(style);
  return `<i class="sky"></i>${hours.join('')}`;
}

function flags() {
  const laneEnds = Array(LANE_COUNT).fill(-Infinity);
  return editedCalls().map((call, i) => {
    if (i === state.selected) return '';
    const x = call.minutes * PIXELS_PER_MINUTE;
    const free = laneEnds.findIndex((end) => end < x);
    const lane = free === -1 ? laneEnds.indexOf(Math.min(...laneEnds)) : free;
    laneEnds[lane] = x + call.name.length * LETTER_WIDTH + FLAG_PADDING;
    return `<i class="flag" style="left:${x}px;top:${5 + lane * LANE_HEIGHT}px">${escapeHtml(call.name)}</i>`;
  }).join('');
}

const stripTransform = (minutes) => `translateX(${-minutes * PIXELS_PER_MINUTE}px)`;

export function tape() {
  const { minutes } = state.draft;
  return `<div class="tape" role="slider" tabindex="0" aria-label="Time" aria-valuemin="0" aria-valuemax="${MINUTES_PER_DAY - 1}"
    aria-valuenow="${minutes}" aria-valuetext="${formatTimeWithPeriod(minutes)}">
    <div class="strip" style="transform:${stripTransform(minutes)}">${skyStrip()}${flags()}</div><i class="needle"></i></div>`;
}

const snap = (minutes) => Math.min(MINUTES_PER_DAY - SNAP_MINUTES, Math.round(minutes / SNAP_MINUTES) * SNAP_MINUTES);

export function wireTape(root, { onPreview, onChange }) {
  const element = root.querySelector('.tape');
  if (!element) return;
  const strip = element.querySelector('.strip');
  let grab = null;
  const minutesAt = (x) => clampToDay(grab.minutes - (x - grab.x) / PIXELS_PER_MINUTE);

  element.addEventListener('pointerdown', (event) => {
    grab = { x: event.clientX, minutes: state.draft.minutes };
    isDragging = true;
    element.setPointerCapture(event.pointerId);
  });
  element.addEventListener('pointermove', (event) => {
    if (!grab) return;
    const minutes = minutesAt(event.clientX);
    strip.style.transform = stripTransform(minutes);
    onPreview(snap(minutes));
  });
  const release = (event) => {
    if (!grab) return;
    const wasDragged = Math.abs(event.clientX - grab.x) > DRAG_THRESHOLD;
    if (wasDragged && event.type === 'pointerup') state.draft.minutes = snap(minutesAt(event.clientX));
    grab = null;
    isDragging = false;
    onChange();
  };
  element.addEventListener('pointerup', release);
  element.addEventListener('pointercancel', release);
  element.addEventListener('keydown', (event) => {
    const step = KEY_STEPS[event.key];
    if (!step) return;
    event.preventDefault();
    moveDraft(step);
    onChange();
    root.querySelector('.tape').focus();
  });
}
