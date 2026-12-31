export class ApiError extends Error {
  constructor(message, status) {
    super(message);
    this.status = status;
  }

  get isConflict() {
    return this.status === 409;
  }
}

async function request(method, path, body) {
  const options = { method };
  if (body instanceof FormData) options.body = body;
  else if (body) Object.assign(options, { body: JSON.stringify(body), headers: { 'Content-Type': 'application/json' } });

  let response;
  try {
    response = await fetch(`/api/${path}`, options);
  } catch (error) {
    throw new ApiError('BugleBoy isn’t responding', 0);
  }
  const data = await response.json().catch(() => ({}));
  if (!response.ok) throw new ApiError(data.error || `BugleBoy answered with error ${response.status}`, response.status);
  return data;
}

const schedulePath = (name) => `schedules/${encodeURIComponent(name)}`;
const soundPath = (key) => `sounds/${encodeURIComponent(key)}`;

function soundForm(file, fields) {
  const form = new FormData();
  form.append('file', file);
  Object.entries(fields).forEach(([name, value]) => form.append(name, value));
  return form;
}

export const soundUrl = (key, sound) => `/api/${soundPath(key)}/audio?v=${encodeURIComponent(sound.file)}`;

export const api = {
  status: () => request('GET', 'status'),
  library: () => request('GET', 'library'),
  setEnabled: (enabled) => request('POST', 'toggle', { enabled }),
  setTheme: (theme) => request('PUT', 'theme', { theme }),
  play: (key) => request('POST', `play/${encodeURIComponent(key)}`),
  stop: () => request('POST', 'stop'),
  system: (action) => request('POST', `system/${action}`),
  saveSchedule: (name, calls, revision) => request('PUT', schedulePath(name), {
    calls: calls.map(({ name: callName, minutes, sound }) => ({ name: callName, minutes, sound })),
    revision,
  }),
  deleteSchedule: (name) => request('DELETE', schedulePath(name)),
  useSchedule: (name) => request('POST', `${schedulePath(name)}/use`),
  replaceSound: (key, file, matchVolume) => request('PUT', soundPath(key), soundForm(file, { matchVolume })),
  addSound: (name, file) => request('POST', 'sounds', soundForm(file, { name })),
  removeSoundFile: (key) => request('DELETE', soundPath(key)),
};
