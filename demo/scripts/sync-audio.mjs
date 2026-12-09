import { execFileSync } from "node:child_process";
import { existsSync, writeFileSync } from "node:fs";
import { fileURLToPath } from "node:url";

const sampleRate = 16000;
const binsPerSecond = 100;
const audio = {};
const lines = { en: ["intro", "latte", "iced", "oat", "outro", "bridge"], ar: ["latte", "iced", "oat"], ja: ["intro", "latte", "iced", "oat", "outro"] };
for (const [language, clips] of Object.entries(lines)) {
  audio[language] = {};
  for (const line of clips) {
    const source = fileURLToPath(new URL(`../public/audio/${language}/${line}.mp3`, import.meta.url));
    if (!existsSync(source)) throw new Error(`Missing voice clip: ${source}`);
    const pcm = execFileSync("ffmpeg", [
      "-v", "error", "-i", source, "-ac", "1", "-ar", String(sampleRate),
      "-f", "s16le", "pipe:1",
    ]);
    const samplesPerBin = sampleRate / binsPerSecond;
    const rms = [];
    for (let start = 0; start < pcm.length; start += samplesPerBin * 2) {
      let sumSquares = 0;
      const end = Math.min(start + samplesPerBin * 2, pcm.length);
      for (let byte = start; byte < end; byte += 2) {
        const sample = pcm.readInt16LE(byte) / 32768;
        sumSquares += sample ** 2;
      }
      rms.push(Math.sqrt(sumSquares / ((end - start) / 2)));
    }
    const peak = Math.max(...rms);
    if (peak < .004) throw new Error(`Clip has no useful audio: ${source}`);
    const choice = line === "latte" || line === "iced" || line === "oat";
    audio[language][line] = {
      seconds: pcm.length / 2 / sampleRate,
      envelope: choice ? rms.map((sample) => Math.round((sample / peak) * 100)) : [],
    };
  }
}
writeFileSync(new URL("../src/audio-data.json", import.meta.url), JSON.stringify(audio));
