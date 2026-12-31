import { currentTheme } from './themes.js';
import { MINUTES_PER_DAY } from './time.js';

const WHITE = [255, 255, 255];
const OVERCAST = [190, 194, 204];
const LAST_MINUTE = MINUTES_PER_DAY - 1;

const toCss = (color) => `rgb(${color.join(',')})`;
const mix = (from, to, amount) => from.map((channel, i) => Math.round(channel + (to[i] - channel) * amount));

function luminance(color) {
  const [red, green, blue] = color.map((channel) => {
    const share = channel / 255;
    return share <= 0.03928 ? share / 12.92 : ((share + 0.055) / 1.055) ** 2.4;
  });
  return 0.2126 * red + 0.7152 * green + 0.0722 * blue;
}

function contrast(a, b) {
  const [lighter, darker] = [luminance(a), luminance(b)].sort((x, y) => y - x);
  return (lighter + 0.05) / (darker + 0.05);
}

function skyAt(minutes) {
  const { stops } = currentTheme();
  const next = stops.findIndex(([at]) => at > minutes);
  const [startsAt, from] = stops[next - 1];
  const [endsAt, to] = stops[next];
  return mix(from, to, (minutes - startsAt) / (endsAt - startsAt));
}

function inkOn(color) {
  const { dark } = currentTheme();
  return contrast(color, WHITE) > contrast(color, dark) ? WHITE : dark;
}

export function skyColors(minutes) {
  const sky = skyAt(Math.min(LAST_MINUTE, minutes));
  return { sky: toCss(sky), ink: toCss(inkOn(sky)) };
}

export function skyStyle(minutes) {
  const { sky, ink } = skyColors(minutes);
  return `--sky:${sky};--on:${ink}`;
}

export function dayGradient({ stops }) {
  const colors = stops.map(([minutes, color]) => `${toCss(color)} ${(minutes / MINUTES_PER_DAY * 100).toFixed(2)}%`);
  return `linear-gradient(90deg,${colors.join()})`;
}

function skyFrame(minutes, isOvercast) {
  const background = isOvercast ? OVERCAST : skyAt(Math.min(LAST_MINUTE, minutes));
  const ink = inkOn(background);
  const surface = ink === WHITE ? mix(background, currentTheme().dark, 0.45) : mix(background, WHITE, 0.55);
  return {
    bg: toCss(background),
    ink: toCss(ink),
    surface: toCss(surface),
    onSurface: toCss(ink),
    press: toCss(mix(background, ink, 0.4)),
    banner: toCss(ink),
    onBanner: toCss(background),
  };
}

function frameAt(minutes, isOvercast) {
  const { frame, overcast } = currentTheme();
  if (!frame) return skyFrame(minutes, isOvercast);
  return isOvercast ? overcast : frame(minutes);
}

export function frameColors(minutes, isOvercast) {
  const { bg, ink, surface, onSurface, press, banner, onBanner } = frameAt(minutes, isOvercast);
  return {
    '--bg': bg,
    '--ink': ink,
    '--surface': surface,
    '--on-surface': onSurface,
    '--press': press,
    '--banner': banner,
    '--on-banner': onBanner,
  };
}
