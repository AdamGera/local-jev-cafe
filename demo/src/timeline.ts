import audioData from "./audio-data.json";
import { languages, type Beat, type Language } from "./captions";

const fallbackSeconds = { intro: 6.6, bridge: 3.1, latte: .8, iced: .8, oat: 1.2, outro: 2.8 };
const voice = audioData as Partial<Record<Language, Partial<Record<Beat, {
  seconds: number;
  envelope: number[];
}>>>>;
const choices = ["latte", "iced", "oat"] as const;

export const video = { width: 1440, height: 810, fps: 30 } as const;

export function isChoice(beat: Beat): beat is typeof choices[number] {
  return beat === "latte" || beat === "iced" || beat === "oat";
}

export function getChapter(language: Language, fps: number) {
  let duration = 0;
  const beats: readonly Beat[] = [language === "en" ? "intro" : "bridge", ...choices, "outro"];
  const scenes = beats.map((beat) => {
    const audioLanguage = beat === "bridge" ? "en" : language;
    const clip = voice[audioLanguage]?.[beat];
    const lead = Math.round((beat === "intro" ? .45 : .33) * fps);
    const speech = Math.ceil((clip?.seconds ?? fallbackSeconds[beat]) * fps);
    const hold = Math.round((isChoice(beat) ? 2.1 : beat === "outro" ? .85 : .65) * fps);
    const scene = {
      beat, lead, speech, duration: lead + speech + hold, start: duration,
      src: clip ? `audio/${audioLanguage}/${beat}.mp3` : undefined,
      envelope: clip?.envelope ?? [],
    };
    duration += scene.duration;
    return scene;
  });
  return { scenes, duration };
}

export function getDuration(language?: Language) {
  return language
    ? getChapter(language, video.fps).duration
    : languages.reduce((sum, item) => sum + getChapter(item, video.fps).duration, 0);
}

export type SceneTiming = ReturnType<typeof getChapter>["scenes"][number];
