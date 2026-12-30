import { showToast } from '../dialogs.js';
import { escapeHtml } from '../html.js';

const WAVE_WIDTH = 960;
const WAVE_HEIGHT = 100;
const MIN_BAR = 4;
const REFRESH_MS = 120;

const audio = new Audio();
let playing = null;

export function listenButton(key, soundKey = '') {
  return `<button type="button" data-listen="${escapeHtml(key)}" data-sound-key="${escapeHtml(soundKey)}">Listen</button>`;
}

export function waveform(key, peaks) {
  const step = WAVE_WIDTH / Math.max(1, peaks.length);
  const bars = peaks.map((peak, i) => {
    const height = Math.max(MIN_BAR, peak);
    return `<rect x="${i * step}" y="${(WAVE_HEIGHT - height) / 2}" width="${step * 0.6}" height="${height}"/>`;
  });
  return `<svg class="wave" data-wave="${escapeHtml(key)}" viewBox="0 0 ${WAVE_WIDTH} ${WAVE_HEIGHT}" preserveAspectRatio="none" aria-hidden="true">${bars.join('')}</svg>`;
}

export function showListening() {
  document.querySelectorAll('[data-listen]').forEach((button) => {
    button.textContent = playing?.key === button.dataset.listen ? 'Stop' : 'Listen';
  });
  document.querySelectorAll('.wave').forEach((wave) => {
    const progress = playing?.wave === wave.dataset.wave ? audio.currentTime / playing.duration : 0;
    [...wave.children].forEach((bar, i, bars) => bar.classList.toggle('heard', progress > 0 && i / bars.length <= progress));
  });
}

export function stopListening() {
  audio.pause();
  playing = null;
  showListening();
}

export function listen({ key, wave, url, duration, volume = 1 }) {
  const wasPlaying = playing?.key;
  stopListening();
  if (wasPlaying === key) return;
  playing = { key, wave, duration };
  audio.src = url;
  audio.volume = Math.min(1, volume);
  audio.play().catch((error) => {
    if (error.name === 'AbortError') return;
    stopListening();
    showToast('This browser couldn’t play that sound');
  });
  showListening();
}

audio.addEventListener('ended', stopListening);
setInterval(() => { if (playing) showListening(); }, REFRESH_MS);
