import { MINUTES_PER_DAY, formatLength, formatTimeWithPeriod } from './time.js';

export const byTime = (a, b) => a.minutes - b.minutes;

export function nextCall(calls, nowMinutes) {
  if (!calls.length) return null;
  const upcoming = calls.findIndex((call) => call.minutes > nowMinutes);
  const isTomorrow = upcoming === -1;
  const index = isTomorrow ? 0 : upcoming;
  const wait = (calls[index].minutes - nowMinutes + MINUTES_PER_DAY) % MINUTES_PER_DAY;
  return { call: calls[index], index, isTomorrow, wait };
}

export function clashingCalls(calls) {
  return calls.filter((call) => calls.some((other) => other !== call && other.minutes === call.minutes));
}

export function freeMinuteFrom(calls, minutes, step) {
  const taken = new Set(calls.map((call) => call.minutes));
  let candidate = minutes % MINUTES_PER_DAY;
  while (taken.has(candidate)) candidate = (candidate + step) % MINUTES_PER_DAY;
  return candidate;
}

export function overrunWarning(calls, sound, duration) {
  const index = calls.findIndex((call, i) => {
    const following = calls[i + 1];
    if (call.sound !== sound || !following || following.minutes === call.minutes) return false;
    return (following.minutes - call.minutes) * 60 < duration;
  });
  if (index === -1) return '';
  return `At ${formatLength(duration)}, ${calls[index].name} would still be playing when ${calls[index + 1].name} starts.`;
}

export function scheduleProblem(name, calls) {
  const clashing = clashingCalls(calls);
  if (clashing.length) return `${name} has more than one call at ${formatTimeWithPeriod(clashing[0].minutes)}`;
  if (calls.some((call) => !call.name.trim())) return `A call in ${name} needs a name`;
  return '';
}

export const comparable = (calls) => JSON.stringify(calls.map(({ name, minutes, sound }) => [name, minutes, sound]));
