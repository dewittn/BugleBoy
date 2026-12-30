const PEAK_COUNT = 96;
const SILENCE = 1e-9;

function measure(samples) {
  const size = Math.max(1, Math.floor(samples.length / PEAK_COUNT));
  const peaks = Array(PEAK_COUNT).fill(0);
  let energy = 0;
  samples.forEach((sample, i) => {
    const slot = Math.min(PEAK_COUNT - 1, Math.floor(i / size));
    energy += sample * sample;
    peaks[slot] = Math.max(peaks[slot], Math.abs(sample));
  });
  const loudest = Math.max(...peaks) || 1;
  return {
    peaks: peaks.map((peak) => Math.round((peak / loudest) * 100)),
    level: 10 * Math.log10(energy / samples.length || SILENCE),
  };
}

export async function readAudioFile(file) {
  const context = new AudioContext();
  try {
    const buffer = await context.decodeAudioData(await file.arrayBuffer());
    return { duration: buffer.duration, url: URL.createObjectURL(file), ...measure(buffer.getChannelData(0)) };
  } catch (error) {
    throw new Error(`${file.name} isn’t an audio file BugleBoy can play. Try an MP3 or WAV.`);
  } finally {
    context.close();
  }
}
