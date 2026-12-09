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
  ja: {
    intro: [
      "声だけで、コーヒーを注文。",
      "Macで動く、ローカル・ジェヴ・カフェです。",
      "さっそく、試してみましょう。",
    ],
    latte: ["カフェラテ。"],
    iced: ["アイス。"],
    oat: ["オーツミルク。"],
    outro: ["アイスのオーツミルクラテ、できあがり。", "あとは、本物のコーヒーだけ。"],
  },
} as const;

export const languages = ["en", "ja", "ar"] as const;
export const beats = ["intro", "ja-bridge", "bridge", "latte", "iced", "oat", "outro"] as const;
export type Language = typeof languages[number];
export type Beat = typeof beats[number];
export function getCaptions(language: Language, beat: Beat): readonly string[] {
  if (beat === "intro") return language === "ja" ? captions.ja.intro : captions.intro;
  if (beat === "ja-bridge") return [];
  return beat === "bridge" ? captions.bridge : captions[language][beat];
}
