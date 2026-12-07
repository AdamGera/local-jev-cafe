export const captions = {
  intro: [
    "Talk to a coffee menu.",
    "Watch it get your order.",
    "The whole thing runs on your Mac, with no per-order API bill.",
  ],
  bridge: ["It works in Arabic, too. Same menu. Same Mac. Listen."],
  en: {
    latte: ["Latte."],
    iced: ["Iced."],
    oat: ["Oat milk."],
    outro: ["There’s your cup. The only thing missing is the coffee."],
  },
  ar: {
    latte: ["لاتيه."],
    iced: ["مثلّجة."],
    oat: ["حليب الشوفان."],
    outro: [],
  },
} as const;

export const languages = ["en", "ar"] as const;
export const beats = ["intro", "bridge", "latte", "iced", "oat", "outro"] as const;
export type Language = typeof languages[number];
export type Beat = typeof beats[number];
export function getCaptions(language: Language, beat: Beat): readonly string[] {
  return beat === "intro" || beat === "bridge" ? captions[beat] : captions[language][beat];
}
