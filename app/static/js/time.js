export const MINUTES_PER_DAY = 1440;
export const NOON = 720;
const LAST_MINUTE = MINUTES_PER_DAY - 1;
const TYPED_TIME = /^(\d{1,2})(?:[:. ]?(\d{2}))?\s*(a|p|am|pm)?\.?$/;

export const padTwo = (number) => String(number).padStart(2, '0');
export const isAfternoon = (minutes) => minutes >= NOON;
export const periodOf = (minutes) => (isAfternoon(minutes) ? 'PM' : 'AM');
export const clampToDay = (minutes) => Math.max(0, Math.min(LAST_MINUTE, minutes));
export const wrapToDay = (minutes) => ((minutes % MINUTES_PER_DAY) + MINUTES_PER_DAY) % MINUTES_PER_DAY;
export const hourOf = (minutes) => Math.floor(minutes / 60) % 12 || 12;
export const formatTime = (minutes) => `${hourOf(minutes)}:${padTwo(Math.floor(minutes % 60))}`;
export const formatTimeWithPeriod = (minutes) => `${formatTime(minutes)} ${periodOf(minutes)}`;

export function formatLength(seconds) {
  if (seconds === null) return '';
  const whole = Math.max(0, Math.round(seconds));
  return `${Math.floor(whole / 60)}:${padTwo(whole % 60)}`;
}

export function formatWait(minutes) {
  const whole = Math.max(1, Math.ceil(minutes));
  if (whole < 60) return `${whole} min`;
  const hours = `${Math.floor(whole / 60)} hr`;
  return whole % 60 ? `${hours} ${whole % 60} min` : hours;
}

export function parseTypedTime(text, previousMinutes) {
  const match = text.trim().toLowerCase().match(TYPED_TIME);
  if (!match) return null;

  const [, hourText, minuteText = '0', period] = match;
  const hour = Number(hourText);
  const minute = Number(minuteText);
  const isTwelveHour = hour >= 1 && hour <= 12;
  if (hour > 23 || minute > 59) return null;
  if (period && !isTwelveHour) return null;
  if (period) return toMinutes(hour, minute, period.startsWith('p'));
  if (isTwelveHour && !hourText.startsWith('0')) return toMinutes(hour, minute, isAfternoon(previousMinutes));
  return hour * 60 + minute;
}

function toMinutes(hour, minute, afternoon) {
  return ((hour % 12) + (afternoon ? 12 : 0)) * 60 + minute;
}
