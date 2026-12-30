import { openDialog } from '../dialogs.js';
import { escapeHtml } from '../html.js';

const LETTER_ROWS = ['1234567890', 'qwertyuiop', 'asdfghjkl', 'zxcvbnm'];

const keys = (row) => [...row].map((key) => `<button type="button" data-key="${key}">${key}</button>`).join('');

function markup(title, value, suggestions, maxLength) {
  const [numbers, top, middle, bottom] = LETTER_ROWS.map(keys);
  const chips = suggestions.map((text) => `<button type="button" data-suggestion="${escapeHtml(text)}">${escapeHtml(text)}</button>`);
  return `<div class="keyboard-top"><label for="keyboard-input">${escapeHtml(title)}</label>
      <input id="keyboard-input" inputmode="none" autocomplete="off" maxlength="${maxLength}" value="${escapeHtml(value)}"></div>
    <div class="suggestions">${chips.join('')}</div>
    <div class="keys"><div>${numbers}</div><div>${top}</div><div class="inset">${middle}</div>
      <div><button type="button" class="wide" data-key="shift">Shift</button>${bottom}<button type="button" class="wide" data-key="erase">Erase</button></div>
      <div><button type="button" class="finish" data-key="cancel">Cancel</button><button type="button" class="space" data-key=" ">Space</button>
        <button type="button" class="finish primary" data-key="done">Done</button></div></div>`;
}

function insert(input, text) {
  const { selectionStart: start, selectionEnd: end, value, maxLength } = input;
  if (value.length - (end - start) + text.length > maxLength) return;
  input.setRangeText(text, start, end, 'end');
}

function erase(input) {
  const { selectionStart: start, selectionEnd: end } = input;
  input.setRangeText('', start === end ? Math.max(0, start - 1) : start, end, 'end');
}

function replaceAll(input, text) {
  input.value = text;
  input.setSelectionRange(text.length, text.length);
}

export function typeText({ title, value = '', suggestions = [], maxLength = 40 }) {
  const dialog = openDialog(markup(title, value, suggestions, maxLength), 'keyboard');
  const input = dialog.querySelector('input');
  let isShifted = false;
  let result = null;

  const setShift = (shifted) => {
    isShifted = shifted;
    dialog.classList.toggle('shifted', shifted);
  };
  const shiftAtWordStart = () => {
    const before = input.value.slice(0, input.selectionStart);
    setShift(before === '' || before.endsWith(' '));
  };
  const finish = (text) => {
    result = text;
    dialog.close();
  };
  const specialKeys = {
    cancel: () => finish(null),
    done: () => finish(input.value.trim()),
    shift: () => setShift(!isShifted),
    erase: () => { erase(input); shiftAtWordStart(); },
  };
  const press = (key) => {
    if (specialKeys[key]) return specialKeys[key]();
    insert(input, isShifted ? key.toUpperCase() : key);
    return shiftAtWordStart();
  };

  input.focus();
  replaceAll(input, value);
  shiftAtWordStart();
  input.addEventListener('input', shiftAtWordStart);
  input.addEventListener('keydown', (event) => { if (event.key === 'Enter') finish(input.value.trim()); });
  dialog.addEventListener('pointerdown', (event) => { if (event.target.closest('button')) event.preventDefault(); });
  dialog.addEventListener('click', (event) => {
    const button = event.target.closest('button');
    if (!button) return;
    if (button.dataset.key) return press(button.dataset.key);
    replaceAll(input, button.dataset.suggestion);
    shiftAtWordStart();
  });
  return new Promise((resolve) => { dialog.addEventListener('close', () => resolve(result)); });
}
