import { applyTheme } from '../themes.js';
import { wireActions } from './actions.js';
import { poll, render, tick, wireScreen } from './screen.js';

const POLL_MS = 2000;
const TICK_MS = 200;

async function keepPolling() {
  await poll();
  setTimeout(keepPolling, POLL_MS);
}

applyTheme(document.documentElement.dataset.theme);
wireScreen();
wireActions();
render();
keepPolling();
setInterval(tick, TICK_MS);
