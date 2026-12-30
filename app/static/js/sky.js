const NAVY = [20, 25, 58];
const WHITE = [255, 255, 255];
const OVERCAST = [190, 194, 204];
const LAST_MINUTE = 1439;

const SKY_STOPS = [
  [0, [20, 27, 61]], [300, [38, 47, 102]], [370, [125, 90, 148]], [410, [240, 146, 124]], [450, [251, 185, 138]],
  [510, [252, 223, 174]], [570, [217, 238, 242]], [660, [174, 220, 240]], [780, [132, 200, 234]],
  [930, [151, 208, 234]], [1000, [246, 220, 154]], [1065, [249, 185, 95]], [1130, [238, 132, 88]],
  [1190, [182, 90, 120]], [1245, [102, 71, 138]], [1300, [51, 58, 120]], [1360, [28, 36, 82]], [1440, [20, 27, 61]],
];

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
  const next = SKY_STOPS.findIndex(([at]) => at > minutes);
  const [startsAt, from] = SKY_STOPS[next - 1];
  const [endsAt, to] = SKY_STOPS[next];
  return mix(from, to, (minutes - startsAt) / (endsAt - startsAt));
}

const inkOn = (color) => (contrast(color, WHITE) > contrast(color, NAVY) ? WHITE : NAVY);

export function skyColors(minutes) {
  const sky = skyAt(Math.min(LAST_MINUTE, minutes));
  return { sky: toCss(sky), ink: toCss(inkOn(sky)) };
}

export function skyStyle(minutes) {
  const { sky, ink } = skyColors(minutes);
  return `--sky:${sky};--on:${ink}`;
}

export function frameColors(minutes, isOvercast) {
  const background = isOvercast ? OVERCAST : skyAt(Math.min(LAST_MINUTE, minutes));
  const ink = inkOn(background);
  const surface = ink === WHITE ? mix(background, NAVY, 0.45) : mix(background, WHITE, 0.55);
  return {
    '--bg': toCss(background),
    '--ink': toCss(ink),
    '--surface': toCss(surface),
    '--press': toCss(mix(background, ink, 0.4)),
  };
}
