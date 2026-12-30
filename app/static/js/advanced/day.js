import { nowMinutes } from '../clock.js';
import { escapeHtml } from '../html.js';
import { clashingCalls } from '../schedule.js';
import { skyStyle } from '../sky.js';
import { MINUTES_PER_DAY, clampToDay, formatTimeWithPeriod, hourOf, periodOf } from '../time.js';

const USUAL_START = 360;
const BAND_MINUTES = 15;
const SNAP_MINUTES = 5;
const DRAG_THRESHOLD = 4;
const LANE_COUNT = 5;
const LANE_HEIGHT = 28;
const LETTER_WIDTH = 7.4;
const LABEL_PADDING = 24;
const MAX_LABEL_WIDTH = 150;

const snap = (minutes) => Math.round(minutes / SNAP_MINUTES) * SNAP_MINUTES;

export class DayStrip {
  #element;
  #store;
  #onAdd;
  #onSelect;
  #drag = null;

  constructor(element, store, { onAdd, onSelect }) {
    this.#element = element;
    this.#store = store;
    this.#onAdd = onAdd;
    this.#onSelect = onSelect;
    element.addEventListener('pointerdown', (event) => this.#grab(event));
    element.addEventListener('pointermove', (event) => this.#dragTo(event));
    element.addEventListener('pointerup', () => this.#release());
    element.addEventListener('pointercancel', () => this.#cancel());
    element.addEventListener('dblclick', (event) => this.#addAt(event));
    new ResizeObserver(() => { if (!this.#drag) this.draw(); }).observe(element);
  }

  draw() {
    this.#element.innerHTML = `${this.#bands()}${this.#hours()}${this.#pins()}<i class="now"></i>`;
    this.drawNow();
  }

  drawNow() {
    const line = this.#element.querySelector('.now');
    line.style.left = this.#percent(nowMinutes());
    line.hidden = nowMinutes() < this.#start;
  }

  highlight(id, isOn) {
    this.#element.querySelector(`[data-pin="${id}"]`)?.classList.toggle('hovered', isOn);
  }

  // --- Layout ---

  get #start() {
    const earliest = Math.min(USUAL_START, ...this.#store.calls.map((call) => call.minutes));
    return Math.floor(earliest / 60) * 60;
  }

  get #minutesPerPixel() { return (MINUTES_PER_DAY - this.#start) / this.#element.clientWidth; }

  #share(minutes) { return (minutes - this.#start) / (MINUTES_PER_DAY - this.#start); }
  #percent(minutes) { return `${this.#share(minutes) * 100}%`; }

  #times(step) {
    const count = (MINUTES_PER_DAY - this.#start) / step;
    return Array.from({ length: count }, (_, i) => this.#start + i * step);
  }

  #bands() {
    const width = `calc(${(this.#share(this.#start + BAND_MINUTES)) * 100}% + 1px)`;
    return this.#times(BAND_MINUTES).map((t) => `<i class="band ${t % 60 ? '' : 'on-hour'}" style="left:${this.#percent(t)};width:${width};${skyStyle(t)}"></i>`).join('');
  }

  #hours() {
    return this.#times(60).map((t) => `<span class="hour" style="left:${this.#percent(t)};${skyStyle(t)}">${hourOf(t)} ${periodOf(t)}</span>`).join('');
  }

  #pins() {
    const clashing = new Set(clashingCalls(this.#store.calls));
    const laneEnds = Array(LANE_COUNT).fill(-Infinity);
    return this.#store.calls.map((call) => {
      const x = this.#share(call.minutes) * this.#element.clientWidth;
      const free = laneEnds.findIndex((end) => end <= x);
      const lane = free === -1 ? laneEnds.indexOf(Math.min(...laneEnds)) : free;
      laneEnds[lane] = x + Math.min(MAX_LABEL_WIDTH, call.name.length * LETTER_WIDTH + LABEL_PADDING);
      const classes = `pin ${this.#store.selected.has(call.id) ? 'selected' : ''} ${clashing.has(call) ? 'clashing' : ''}`;
      const name = escapeHtml(call.name || 'New call');
      return `<div class="${classes}" data-pin="${call.id}" style="left:${this.#percent(call.minutes)};--top:${6 + lane * LANE_HEIGHT}px">
        <button tabindex="-1" title="${name}, ${formatTimeWithPeriod(call.minutes)}">${name}</button></div>`;
    }).join('');
  }

  // --- Dragging ---

  #grab(event) {
    const pin = event.target.closest('.pin');
    if (!pin || event.button) return;
    const id = Number(pin.dataset.pin);
    const ids = this.#store.selected.has(id) ? new Set(this.#store.selected) : new Set([id]);
    this.#drag = { id, ids, x: event.clientX, shift: 0, hasMoved: false, extends: event.shiftKey || event.metaKey || event.ctrlKey };
    this.#element.setPointerCapture(event.pointerId);
  }

  #dragTo(event) {
    const drag = this.#drag;
    if (!drag) return;
    const distance = event.clientX - drag.x;
    if (!drag.hasMoved && Math.abs(distance) < DRAG_THRESHOLD) return;
    drag.hasMoved = true;
    const lead = this.#store.find(drag.id);
    const wanted = snap(lead.minutes + distance * this.#minutesPerPixel) - lead.minutes;
    drag.shift = this.#store.furthestMove(drag.ids, wanted);
    drag.ids.forEach((id) => {
      const pin = this.#element.querySelector(`[data-pin="${id}"]`);
      pin.classList.add('dragging');
      pin.style.left = this.#percent(this.#store.find(id).minutes + drag.shift);
    });
    this.#element.querySelector(`[data-pin="${drag.id}"] button`).textContent = formatTimeWithPeriod(lead.minutes + drag.shift);
  }

  #release() {
    if (!this.#drag) return;
    const { id, ids, shift, hasMoved, extends: isExtending } = this.#drag;
    this.#drag = null;
    if (!hasMoved) return this.#onSelect(id, isExtending);
    if (shift) return this.#store.move(ids, shift);
    return this.draw();
  }

  #cancel() {
    this.#drag = null;
    this.draw();
  }

  #addAt(event) {
    if (event.target.closest('.pin')) return;
    const x = event.clientX - this.#element.getBoundingClientRect().left;
    this.#onAdd(clampToDay(snap(this.#start + x * this.#minutesPerPixel)));
  }
}
