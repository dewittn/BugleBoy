import { api, soundUrl } from '../api.js';
import { ask, dialogForm, openDialog, showToast, whenClosed } from '../dialogs.js';
import { escapeHtml } from '../html.js';
import { overrunWarning } from '../schedule.js';
import { formatLength } from '../time.js';
import { readAudioFile } from './audio-file.js';
import { listen, listenButton, showListening, stopListening, waveform } from './listening.js';

const NOTICEABLE_DB = 4;
const LARGE_DB = 9;
const MAX_SOUND_NAME = 30;

const timesADay = (count) => (count === 1 ? 'once a day' : `${count} times a day`);
const warning = (text) => (text ? `<p class="warning">${escapeHtml(text)}</p>` : '');

function nameFromFile(filename) {
  return filename.replace(/\.[^.]+$/, '').replace(/([a-z])([A-Z])/g, '$1 $2').replace(/[^\p{L}\p{N}-]+/gu, ' ').trim().slice(0, MAX_SOUND_NAME);
}

function loudnessChoice(difference) {
  if (Math.abs(difference) < NOTICEABLE_DB) return '';
  const amount = `${Math.abs(difference) >= LARGE_DB ? 'much ' : ''}${difference > 0 ? 'louder' : 'quieter'}`;
  return `<label><input type="checkbox" name="match" checked>The new file is ${amount}. Match the current volume.</label>`;
}

export class SoundsPanel {
  #element;
  #sounds;
  #campCalls;
  #campSchedule;
  #reload;
  #picker;
  #replacing = null;

  constructor(element, { sounds, campCalls, campSchedule, reload }) {
    this.#element = element;
    this.#sounds = sounds;
    this.#campCalls = campCalls;
    this.#campSchedule = campSchedule;
    this.#reload = reload;
    this.#picker = element.querySelector('input[type=file]');
    element.addEventListener('click', (event) => this.#click(event));
    this.#picker.addEventListener('change', () => this.#picked());
    this.#acceptDrops();
  }

  draw() {
    const items = Object.entries(this.#sounds()).map(([key, sound]) => this.#item(key, sound));
    this.#element.querySelector('ul').innerHTML = items.join('');
    showListening();
  }

  #uses(key) { return this.#campCalls().filter((call) => call.sound === key).length; }

  #item(key, sound) {
    const count = this.#uses(key);
    const details = [formatLength(sound.duration), count ? timesADay(count) : 'not used'].filter(Boolean).join(', ');
    const removal = sound.isReplaced ? 'Put original back' : 'Remove';
    return `<li class="sound" data-sound="${escapeHtml(key)}"><div class="top"><b>${escapeHtml(sound.label)}</b><span>${details}</span>
      ${sound.isReplaced || sound.isAdded ? `<button data-sound-action="remove">${removal}</button>` : ''}
      ${listenButton(`sound-${key}`, key)}
      <button data-sound-action="replace">Replace</button></div>
      ${waveform(key, sound.peaks)}${warning(overrunWarning(this.#campCalls(), key, sound.duration ?? 0))}</li>`;
  }

  #click(event) {
    const button = event.target.closest('[data-sound-action]');
    if (!button) return;
    const key = button.closest('.sound')?.dataset.sound ?? null;
    if (button.dataset.soundAction === 'remove') {
      this.#remove(key);
      return;
    }
    this.#replacing = key;
    this.#picker.click();
  }

  #picked() {
    const [file] = this.#picker.files;
    this.#picker.value = '';
    if (file) this.#receive(this.#replacing, file);
  }

  async #receive(key, file) {
    try {
      const audio = await readAudioFile(file);
      await (key ? this.#replace(key, file, audio) : this.#add(file, audio));
      URL.revokeObjectURL(audio.url);
    } catch (error) {
      showToast(error.message);
    }
  }

  // --- Changes ---

  async #replace(key, file, audio) {
    const current = this.#sounds()[key];
    const difference = current.level === null ? 0 : audio.level - current.level;
    const dialog = openDialog(this.#replaceMarkup(key, file, audio, difference), 'ask');
    dialog.addEventListener('click', (event) => {
      const button = event.target.closest('[data-listen]');
      if (!button) return;
      const isMatching = dialog.querySelector('[name=match]')?.checked;
      const choices = {
        current: { url: soundUrl(key, current), duration: current.duration },
        replacement: { url: audio.url, duration: audio.duration, volume: isMatching ? 10 ** (-difference / 20) : 1 },
      };
      const choice = button.dataset.listen;
      listen({ key: choice, wave: choice, ...choices[choice] });
    });
    const { answer, fields } = await whenClosed(dialog);
    stopListening();
    if (answer !== 'yes') return;
    showToast(`Sending ${current.label} to BugleBoy…`);
    await api.replaceSound(key, file, fields.has('match'));
    await this.#reload();
    showToast(`${current.label} replaced`);
  }

  #replaceMarkup(key, file, audio, difference) {
    const { label, duration, peaks } = this.#sounds()[key];
    const count = this.#uses(key);
    const usage = `${count ? `It plays ${timesADay(count)}` : 'It isn’t used'} in ${this.#campSchedule()}. The change applies to every schedule.`;
    const side = (id, title, seconds, bars) => `<div class="side"><div class="top"><b>${escapeHtml(title)}</b><span>${formatLength(seconds)}</span>${listenButton(id)}</div>${waveform(id, bars)}</div>`;
    return dialogForm(`<h1>Replace ${escapeHtml(label)}?</h1><p>${escapeHtml(usage)}</p>
      ${side('current', 'Now', duration, peaks)}${side('replacement', file.name, audio.duration, audio.peaks)}
      ${warning(overrunWarning(this.#campCalls(), key, audio.duration))}${loudnessChoice(difference)}`, { yes: `Replace ${label}`, no: 'Keep current' });
  }

  async #add(file, audio) {
    const body = `<h1>Add a sound</h1><p>${escapeHtml(file.name)}, ${formatLength(audio.duration)}</p>
      <label>Name <input name="name" required maxlength="${MAX_SOUND_NAME}" value="${escapeHtml(nameFromFile(file.name))}" autofocus></label>`;
    const { answer, fields } = await whenClosed(openDialog(dialogForm(body, { yes: 'Add sound' }), 'ask'));
    if (answer !== 'yes') return;
    const name = fields.get('name').trim();
    showToast(`Sending ${name} to BugleBoy…`);
    await api.addSound(name, file);
    await this.#reload();
    showToast(`${name} added`);
  }

  async #remove(key) {
    const { label, isReplaced } = this.#sounds()[key];
    const question = isReplaced
      ? { title: `Put the original ${label} back?`, body: 'The file you added will be deleted.', yes: 'Put it back' }
      : { title: `Remove ${label}?`, body: 'Its file will be deleted.', yes: 'Remove', no: 'Keep it', isDangerous: true };
    if (await ask(question) !== 'yes') return;
    try {
      await api.removeSoundFile(key);
      await this.#reload();
      showToast(isReplaced ? `${label} is back to the original` : `${label} removed`);
    } catch (error) {
      showToast(error.message);
    }
  }

  // --- Dropping files ---

  #acceptDrops() {
    const zoneOf = (event) => event.target.closest?.('.sound, .adder') ?? null;
    const mark = (zone) => this.#element.querySelectorAll('.sound, .adder').forEach((item) => item.classList.toggle('over', item === zone));
    document.addEventListener('dragover', (event) => {
      if (!event.dataTransfer.types.includes('Files')) return;
      event.preventDefault();
      const zone = document.querySelector('dialog[open]') ? null : zoneOf(event);
      event.dataTransfer.dropEffect = zone ? 'copy' : 'none';
      mark(zone);
    });
    document.addEventListener('dragleave', (event) => { if (!event.relatedTarget) mark(null); });
    document.addEventListener('drop', (event) => {
      event.preventDefault();
      mark(null);
      const zone = document.querySelector('dialog[open]') ? null : zoneOf(event);
      const [file] = event.dataTransfer.files;
      if (zone && file) this.#receive(zone.dataset.sound ?? null, file);
    });
  }
}
