import { showToast } from '../dialogs.js';
import { escapeHtml } from '../html.js';
import { clashingCalls } from '../schedule.js';
import { skyStyle } from '../sky.js';
import { formatTimeWithPeriod, parseTypedTime } from '../time.js';

const ROW = `<td><input type="checkbox" data-field="selected"></td>
  <td class="col-time"><input data-field="time" spellcheck="false" autocomplete="off"></td>
  <td><input data-field="name" maxlength="40" autocomplete="off"></td>
  <td class="col-sound"><select data-field="sound"></select></td>
  <td class="col-actions"><button class="quiet danger remove" data-action="deleteOne">Delete</button><button class="quiet" data-listen=""></button></td>`;

const NEXT_ROW_KEYS = ['Enter', 'ArrowDown'];

export class CallTable {
  #store;
  #sounds;
  #body;
  #element;
  #lastPicked = null;

  constructor(element, store, sounds) {
    this.#element = element;
    this.#body = element.querySelector('tbody');
    this.#store = store;
    this.#sounds = sounds;
    element.addEventListener('click', (event) => this.#pick(event));
    element.addEventListener('change', (event) => this.#commit(event));
    element.addEventListener('keydown', (event) => this.#moveBetweenRows(event));
  }

  draw() {
    const { calls, selected } = this.#store;
    const clashing = new Set(clashingCalls(calls));
    const focused = document.activeElement;
    const existing = new Map([...this.#body.children].map((row) => [Number(row.dataset.id), row]));
    calls.forEach((call, i) => {
      const row = existing.get(call.id) ?? this.#newRow(call);
      existing.delete(call.id);
      if (this.#body.children[i] !== row) this.#body.insertBefore(row, this.#body.children[i] ?? null);
      row.className = `${selected.has(call.id) ? 'selected' : ''} ${clashing.has(call) ? 'clashing' : ''}`;
      this.#fill(row, call);
    });
    existing.forEach((row) => row.remove());
    if (focused !== document.activeElement && this.#element.contains(focused)) focused.focus({ preventScroll: true });

    const all = this.#element.querySelector('[data-select-all]');
    all.checked = calls.length > 0 && selected.size === calls.length;
    all.indeterminate = selected.size > 0 && !all.checked;
    this.#element.hidden = calls.length === 0;
  }

  repaint() {
    [...this.#body.children].forEach((row) => {
      const { minutes } = this.#store.find(Number(row.dataset.id));
      row.querySelector('[data-field=time]').style.cssText = skyStyle(minutes);
    });
  }

  focusName(id) {
    const row = this.#rowOf(id);
    row.scrollIntoView({ block: 'center' });
    row.querySelector('[data-field=name]').focus({ preventScroll: true });
  }

  reveal(id) { this.#rowOf(id)?.scrollIntoView({ block: 'nearest' }); }

  #rowOf(id) { return this.#body.querySelector(`[data-id="${id}"]`); }

  #newRow(call) {
    const row = document.createElement('tr');
    row.dataset.id = call.id;
    row.innerHTML = ROW;
    return row;
  }

  #fill(row, call) {
    const field = (name) => row.querySelector(`[data-field=${name}]`);
    const sounds = this.#sounds();
    const options = Object.entries(sounds).map(([key, { label }]) => `<option value="${escapeHtml(key)}">${escapeHtml(label)}</option>`).join('');
    if (row.dataset.options !== options) {
      row.dataset.options = options;
      field('sound').innerHTML = options;
    }
    field('selected').checked = this.#store.selected.has(call.id);
    field('time').value = formatTimeWithPeriod(call.minutes);
    field('time').style.cssText = skyStyle(call.minutes);
    field('name').value = call.name;
    field('sound').value = call.sound;
    const described = call.name || 'the new call';
    field('selected').setAttribute('aria-label', `Select ${described}`);
    field('time').setAttribute('aria-label', `Time for ${described}`);
    field('name').setAttribute('aria-label', 'Name');
    field('sound').setAttribute('aria-label', `Bugle call for ${described}`);
    Object.assign(row.querySelector('[data-listen]').dataset, { listen: `call-${call.id}`, soundKey: call.sound });
  }

  #pick(event) {
    const box = event.target.closest('[data-field=selected]');
    if (!box) return;
    const id = Number(box.closest('tr').dataset.id);
    this.#rangeTo(id, event.shiftKey).forEach((picked) => {
      if (box.checked) this.#store.selected.add(picked);
      else this.#store.selected.delete(picked);
    });
    this.#lastPicked = id;
    this.#element.dispatchEvent(new CustomEvent('selection', { bubbles: true }));
  }

  #rangeTo(id, extend) {
    const ids = this.#store.calls.map((call) => call.id);
    const from = ids.indexOf(this.#lastPicked);
    if (!extend || from === -1) return [id];
    const [start, end] = [from, ids.indexOf(id)].sort((a, b) => a - b);
    return ids.slice(start, end + 1);
  }

  #commit(event) {
    const input = event.target;
    if (input.matches('[data-select-all]')) {
      this.#store.selected = new Set(input.checked ? this.#store.calls.map((call) => call.id) : []);
      this.#element.dispatchEvent(new CustomEvent('selection', { bubbles: true }));
      return;
    }
    const readers = { time: () => this.#readTime(input), name: () => ({ name: input.value.trim() }), sound: () => ({ sound: input.value }) };
    const read = readers[input.dataset.field];
    if (!read) return;
    const call = this.#store.find(Number(input.closest('tr').dataset.id));
    const fields = read();
    const isUnchanged = !fields || Object.entries(fields).every(([key, value]) => call[key] === value);
    if (isUnchanged) this.#fill(input.closest('tr'), call);
    else this.#store.updateCall(call.id, fields);
  }

  #readTime(input) {
    const call = this.#store.find(Number(input.closest('tr').dataset.id));
    const minutes = parseTypedTime(input.value, call.minutes);
    if (minutes !== null) return { minutes };
    showToast('Type a time like 7:15 AM');
    return null;
  }

  #moveBetweenRows(event) {
    const input = event.target;
    if (!input.matches('[data-field=time], [data-field=name]')) return;
    const row = input.closest('tr');
    if (event.key === 'Escape') {
      this.#fill(row, this.#store.find(Number(row.dataset.id)));
      input.blur();
      return;
    }
    const isForward = NEXT_ROW_KEYS.includes(event.key);
    if (!isForward && event.key !== 'ArrowUp') return;
    event.preventDefault();
    const target = isForward ? row.nextElementSibling : row.previousElementSibling;
    if (!target) return input.blur();
    const next = target.querySelector(`[data-field=${input.dataset.field}]`);
    next.focus();
    return next.select();
  }
}
