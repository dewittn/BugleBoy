const SECONDS_PER_DAY = 86400;

let syncedSeconds = 0;
let syncedAt = performance.now();

export function syncClock(seconds) {
  syncedSeconds = seconds;
  syncedAt = performance.now();
}

export function nowSeconds() {
  return Math.floor(syncedSeconds + (performance.now() - syncedAt) / 1000) % SECONDS_PER_DAY;
}

export const nowMinutes = () => nowSeconds() / 60;
