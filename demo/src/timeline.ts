import audioData from "./audio-data.json";
import { languages, type Beat, type Language } from "./captions";

const fallbackSeconds = { intro: 6.6, "ja-bridge": 1.5, bridge: 3.1, latte: .8, iced: .8, oat: 1.2, outro: 2.8 };
const voice = audioData as Partial<Record<Language, Partial<Record<Beat, {
  seconds: number;
  envelope: number[];
}>>>>;
const choices = ["latte", "iced", "oat"] as const;

export const video = { width: 1440, height: 810, fps: 30 } as const;

const openings = { en: "intro", ja: "ja-bridge", ar: "bridge" } as const;

export function isChoice(beat: Beat): beat is typeof choices[number] {
  return beat === "latte" || beat === "iced" || beat === "oat";
}

function getChapter(language: Language, fps: number, combined: boolean) {
  let duration = 0;
  const opening = combined ? openings[language] : language === "ar" ? "bridge" : "intro";
  const closing = !combined || language === "ar" ? ["outro"] as const : [];
  const beats: readonly Beat[] = [opening, ...choices, ...closing];
  const scenes = beats.map((beat) => {
    const audioLanguage = beat === "bridge" ? "en" : language;
    const clip = voice[audioLanguage]?.[beat];
    const silentCard = beat === "ja-bridge" || (combined && beat === "outro");
    const lead = Math.round((beat === "intro" ? .45 : .33) * fps);
    const speech = Math.ceil((clip?.seconds ?? fallbackSeconds[beat]) * fps);
    const hold = Math.round((isChoice(beat) ? (combined ? 1.5 : 2.1) : beat === "outro" ? .85 : .65) * fps);
    const scene = {
      beat, lead, speech, combined, start: duration,
      duration: silentCard ? Math.round(1.5 * fps) : lead + speech + hold,
      src: clip ? `audio/${audioLanguage}/${beat}.mp3` : undefined,
      envelope: clip?.envelope ?? [],
    };
    duration += scene.duration;
    return scene;
  });
  return { scenes, duration };
}

export function getFilmChapters(language: Language | undefined, fps: number) {
  let offset = 0;
  const chapters = (language ? [language] : languages).map((lang) => {
    const chapter = getChapter(lang, fps, !language);
    const start = offset;
    offset += chapter.duration;
    return { ...chapter, language: lang, start };
  });
  if (!language) {
    const closing = chapters.at(-1)?.scenes.at(-1);
    if (closing) closing.duration += Math.max(0, Math.round(40 * fps) - offset);
  }
  return chapters;
}

export function getDuration(language?: Language) {
  const last = getFilmChapters(language, video.fps).at(-1);
  const scene = last?.scenes.at(-1);
  return last && scene ? last.start + scene.start + scene.duration : 0;
}

export type SceneTiming = ReturnType<typeof getChapter>["scenes"][number];
