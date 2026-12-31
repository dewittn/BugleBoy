const toRgb = (hex) => [1, 3, 5].map((start) => parseInt(hex.slice(start, start + 2), 16));
const at = (hour, minute, hex) => [hour * 60 + minute, toRgb(hex)];

const YMCA_NIGHT_ENDS = 360;
const YMCA_NIGHT_STARTS = 1230;

const YMCA_NIGHT = {
  bg: '#431f6d', ink: '#ffffff', surface: '#6b3fa0', onSurface: '#ffffff', press: '#9a78c2', banner: '#ffffff', onBanner: '#431f6d',
};
const YMCA_DAY = {
  bg: '#ffffff', ink: '#231f20', surface: '#e9e4f0', onSurface: '#231f20', press: '#b9a6d1', banner: '#5c2e91', onBanner: '#ffffff',
};
const CLASSIC_FRAME = {
  bg: '#17402a', ink: '#ffffff', surface: '#a9aeab', onSurface: '#10261a', press: '#7f8f86', banner: '#ffffff', onBanner: '#10261a',
};

const isYmcaNight = (minutes) => minutes < YMCA_NIGHT_ENDS || minutes >= YMCA_NIGHT_STARTS;

export const THEMES = {
  daylight: {
    label: 'Daylight',
    dark: toRgb('#14193a'),
    stops: [
      at(0, 0, '#141b3d'), at(5, 0, '#262f66'), at(6, 10, '#7d5a94'), at(6, 50, '#f0927c'),
      at(7, 30, '#fbb98a'), at(8, 30, '#fcdfae'), at(9, 30, '#d9eef2'), at(11, 0, '#aedcf0'),
      at(13, 0, '#84c8ea'), at(15, 30, '#97d0ea'), at(16, 40, '#f6dc9a'), at(17, 45, '#f9b95f'),
      at(18, 50, '#ee8458'), at(19, 50, '#b65a78'), at(20, 45, '#66478a'), at(21, 40, '#333a78'),
      at(22, 40, '#1c2452'), at(24, 0, '#141b3d'),
    ],
  },
  ymca: {
    label: 'Modern YMCA',
    dark: toRgb('#231f20'),
    stops: [
      at(0, 0, '#431f6d'), at(5, 0, '#5c2e91'), at(5, 59, '#92278f'),
      at(6, 0, '#f47920'), at(7, 0, '#f47920'), at(8, 30, '#fcaf17'), at(8, 59, '#fcaf17'),
      at(9, 0, '#20bdbe'), at(12, 0, '#00aeef'), at(14, 0, '#00aeef'), at(17, 29, '#20bdbe'),
      at(17, 30, '#fcaf17'), at(19, 0, '#f47920'), at(19, 44, '#f47920'),
      at(19, 45, '#c6168d'), at(20, 45, '#92278f'), at(21, 45, '#5c2e91'), at(24, 0, '#431f6d'),
    ],
    frame: (minutes) => (isYmcaNight(minutes) ? YMCA_NIGHT : YMCA_DAY),
    overcast: {
      bg: '#c9c9cc', ink: '#231f20', surface: '#e6e6e8', onSurface: '#231f20', press: '#97979c', banner: '#231f20', onBanner: '#ffffff',
    },
  },
  classic: {
    label: 'Classic camp',
    dark: toRgb('#10261a'),
    stops: [
      at(0, 0, '#245539'), at(5, 0, '#2f6847'), at(5, 59, '#3a7351'),
      at(6, 0, '#949a97'), at(7, 40, '#a9aeab'), at(9, 0, '#d3d7d4'), at(11, 0, '#e9ecea'),
      at(14, 0, '#e9ecea'), at(17, 0, '#cbd0cd'), at(19, 0, '#a9aeab'), at(19, 59, '#949a97'),
      at(20, 0, '#3a7351'), at(21, 30, '#2f6847'), at(24, 0, '#245539'),
    ],
    frame: () => CLASSIC_FRAME,
    overcast: {
      bg: '#a4a9a6', ink: '#10261a', surface: '#d3d7d4', onSurface: '#10261a', press: '#747b77', banner: '#10261a', onBanner: '#ffffff',
    },
  },
};

let current = 'daylight';

export const themeName = () => current;
export const currentTheme = () => THEMES[current];

export function setTheme(name) {
  if (name === current || !THEMES[name]) return false;
  current = name;
  return true;
}

export function applyTheme(name) {
  const isChanged = setTheme(name);
  if (isChanged) document.documentElement.dataset.theme = name;
  return isChanged;
}
