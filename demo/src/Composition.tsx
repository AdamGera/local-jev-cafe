import {
  AbsoluteFill, Audio, Easing, Img, interpolate, Sequence, staticFile,
  useCurrentFrame, useVideoConfig,
} from "remotion";
import { getCaptions, type Language } from "./captions";
import { art, type Portrait } from "./illustrations";
import { getFilmChapters, isChoice, type SceneTiming } from "./timeline";
import "./film.css";

const copy = {
  en: {
    language: "English",
    opener: ["A coffee menu", "you can talk to."],
    openerNote: "Runs on your Mac. No per-order API bill.",
    headings: {
      latte: ["Choose your", "coffee"],
      iced: ["Hot or", "iced?"],
      oat: ["Choose your", "milk"],
    },
    steps: ["Coffee", "Temperature", "Milk"],
    cup: "Your cup",
    another: "Build another cup",
    labels: {
      cafe: "", cappuccino: "Cappuccino", americano: "Americano", latte: "Latte",
      espresso: "Espresso", flatWhite: "Flat white", mocha: "Mocha", hot: "Hot", iced: "Iced",
      whole: "Whole milk", skim: "Skim milk", lactoseFree: "Lactose-free milk", oat: "Oat milk",
      soy: "Soy milk", almond: "Almond milk", coconut: "Coconut milk",
    },
    ending: ["Your cup,", "your way."],
  },
  ar: {
    language: "العربية",
    opener: ["منيو قهوة", "بتحكي معه."],
    openerNote: "بيشتغل عالماك. ما في فاتورة عَ كلّ طلب.",
    headings: {
      latte: ["اختر", "قهوتك"],
      iced: ["ساخنة أم", "مثلجة؟"],
      oat: ["اختر", "نوع الحليب"],
    },
    steps: ["القهوة", "الحرارة", "الحليب"],
    cup: "قهوتك",
    another: "حضّر كوبًا آخر",
    labels: {
      cafe: "", cappuccino: "كابتشينو", americano: "أمريكانو", latte: "لاتيه",
      espresso: "إسبريسو", flatWhite: "فلات وايت", mocha: "موكا", hot: "ساخنة", iced: "مثلجة",
      whole: "حليب كامل الدسم", skim: "حليب خالي الدسم", lactoseFree: "حليب خالٍ من اللاكتوز",
      oat: "حليب الشوفان", soy: "حليب الصويا", almond: "حليب اللوز", coconut: "حليب جوز الهند",
    },
    ending: ["قهوتك", "على ذوقك."],
  },
  ja: {
    language: "日本語",
    opener: ["声で頼める", "コーヒー。"],
    openerNote: "Macの中で動く、小さなカフェ。",
    headings: {
      latte: ["コーヒー", "を選ぶ"],
      iced: ["ホット？", "アイス？"],
      oat: ["ミルク", "を選ぶ"],
    },
    steps: ["コーヒー", "温度", "ミルク"],
    cup: "あなたの一杯",
    another: "もう一杯作る",
    labels: {
      cafe: "", cappuccino: "カプチーノ", americano: "アメリカーノ", latte: "カフェラテ",
      espresso: "エスプレッソ", flatWhite: "フラットホワイト", mocha: "カフェモカ",
      hot: "ホット", iced: "アイス", whole: "普通の牛乳", skim: "無脂肪乳",
      lactoseFree: "乳糖不使用の牛乳", oat: "オーツミルク", soy: "豆乳",
      almond: "アーモンドミルク", coconut: "ココナッツミルク",
    },
    ending: ["お好みの一杯が", "できました。"],
  },
};
type Choice = "latte" | "iced" | "oat";
type MenuOption = keyof typeof copy.en.labels;

const board = {
  latte: { step: 0, cols: 3, options: ["cappuccino", "americano", "latte", "espresso", "flatWhite", "mocha"] },
  iced: { step: 1, cols: 2, options: ["hot", "iced"] },
  oat: { step: 2, cols: 4, options: ["whole", "skim", "lactoseFree", "oat", "soy", "almond", "coconut"] },
} as const;

const progress = (frame: number, from: number, to: number) => interpolate(
  frame, [from, to], [0, 1], {
    easing: Easing.bezier(.23, .68, .34, 1),
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  },
);

function Flower() {
  return (
    <svg aria-hidden="true" viewBox="0 0 40 40" className="film-flower">
      <path fill="currentColor" d="M19 13C17 3 8 1 7 8c-1 4 3 8 6 10C2 14-2 24 4 27c3 2 7 1 12-2-4 9 0 16 6 13 4-3 3-8 2-13 6 7 14 5 14-1 0-4-5-6-11-6C35 12 33 4 27 5c-5 0-6 5-8 8Z" />
      <circle fill="#9f7743" cx="20" cy="20" r="3.5" />
    </svg>
  );
}

function Header({ language }: { language: Language }) {
  return (
    <header className="film-header">
      <div className="film-brand"><Flower /><bdi lang="en" dir="ltr">Local Jev Cafe</bdi></div>
      <span className="film-language">{copy[language].language}</span>
    </header>
  );
}

function Garden({ portrait, show, large = false }: { portrait: Portrait; show: number; large?: boolean }) {
  return (
    <div className={large ? "film-garden film-garden--large" : "film-garden"}>
      <div className="garden-orbit" aria-hidden="true" />
      <div className="garden-leaf garden-leaf--bottom" aria-hidden="true" />
      {large && <div className="garden-leaf garden-leaf--top" aria-hidden="true" />}
      <Img className="film-drink" src={art[portrait]} alt="" style={{
        opacity: .84 + .16 * show,
        scale: .96 + show * .04,
        translate: `0 ${(1 - show) * 16}px`,
      }} />
      <svg viewBox="0 0 460 407" className="garden-etch" aria-hidden="true">
        <path d="M7 316c142 17 318-116 446-181M8 324c89-9 184-54 269-92m27-10c56-31 110-39 148-73M93 396c64-27 108-52 134-83m177-237c-38 16-64 17-87 27" />
        <path d="M42 81v30m-15-15h30m348 199v29m-15-15h30" />
      </svg>
    </div>
  );
}

function getOptionArt(id: MenuOption): string {
  return art[id === "hot" ? "latte" : id];
}

function OrderProgress({ language, step }: { language: Language; step: number }) {
  return (
    <ol className="film-progress">
      {copy[language].steps.map((label, index) => (
        <li key={label} className={step === index ? "is-active" : step > index ? "is-done" : ""}>
          <span>{step > index ? "✓" : index + 1}</span>{label}
        </li>
      ))}
    </ol>
  );
}

function CupSummary({ language, step }: { language: Language; step: number }) {
  const text = copy[language];
  return (
    <div className="film-summary">
      <h2>{text.cup}</h2>
      <dl>
        {(["latte", "iced", "oat"] as const).map((key, index) => (
          <div key={key}><dt>{text.steps[index]}</dt><dd>{step > index ? text.labels[key] : "—"}</dd></div>
        ))}
      </dl>
    </div>
  );
}

function Waveform({ scene, frame }: { scene: SceneTiming; frame: number }) {
  const elapsed = frame - scene.lead;
  const binProgress = Math.round(elapsed * scene.envelope.length / scene.speech);
  const listening = frame >= Math.max(0, scene.lead - 4) && frame < scene.lead + scene.speech + 5;
  return (
    <div className={`film-mic${listening ? " is-listening" : ""}`}>
      {listening ? (
        <>
          <svg className="film-wave" viewBox="0 0 120 36" aria-hidden="true">
            {Array.from({ length: 27 }, (_, i) => {
              // Scroll through RMS values generated from the same clip heard in the scene.
              const envelope = scene.envelope[binProgress - (26 - i) * 2] ?? 0;
              const half = .8 + envelope * .16;
              return <path key={i} d={`M${4 + 4.3 * i} ${18 - half}l.4 ${2 * half}`} />;
            })}
          </svg>
          <svg className="film-mic-icon" viewBox="0 0 24 24" aria-hidden="true"><rect x="6" y="6" width="12" height="12" rx="2" fill="currentColor" /></svg>
        </>
      ) : (
        <svg className="film-mic-icon" viewBox="0 0 24 24" aria-hidden="true">
          <path fill="none" stroke="currentColor" strokeWidth="1.7" strokeLinecap="round" d="M9 6a3 3 0 0 1 6 0v5a3 3 0 0 1-6 0zm-2.7 4.8a5.7 5.7 0 0 0 11.4 0M12 17v4m-3 0h6" />
        </svg>
      )}
    </div>
  );
}

function ChoiceGrid({ language, beat, amount, landed, frame, exit, fps }: {
  language: Language; beat: Choice; amount: number; landed: boolean; frame: number; exit: number; fps: number;
}) {
  const { cols, options } = board[beat];
  return (
    <div className={`film-options film-options--${cols}`}>
      {options.map((id, index) => {
        const selected = beat === id && amount > 0;
        const enterAt = (.04 + index * .018) * fps;
        const enter = progress(frame, enterAt, enterAt + .25 * fps);
        const leaveAt = exit + index * .016 * fps;
        const leave = progress(frame, leaveAt, leaveAt + .21 * fps);
        return (
          <div key={id} className={`film-choice${selected ? " is-picked" : ""}`} style={{
            opacity: enter * (1 - leave) * (id === beat ? 1 : 1 - .25 * amount),
            translate: `0 ${14 * (1 - enter) - 10 * leave}px`,
          }}>
            <Img src={getOptionArt(id)} alt="" />
            <span>{copy[language].labels[id]}</span>
            {selected && landed && <i aria-hidden="true">✓</i>}
          </div>
        );
      })}
    </div>
  );
}

function Flight({ language, beat, amount }: { language: Language; beat: Choice; amount: number }) {
  const { cols, options } = board[beat];
  const list: readonly MenuOption[] = options;
  const index = list.indexOf(beat);
  const colWidth = (666 - 14 * (cols - 1)) / cols;
  const originX = 64 + index % cols * (colWidth + 14) + colWidth / 2;
  const originY = beat === "iced" ? 476 : 418;
  const x = interpolate(amount, [0, 1], [originX, 1094]);
  const y = interpolate(amount, [0, 1], [originY, 425]) - 95 * Math.sin(amount * Math.PI);
  const rtl = language === "ar";
  return (
    <Img alt="" src={art[beat]} className="film-flight" style={{
      left: rtl ? 1440 - x : x, top: y,
      scale: interpolate(amount, [0, .25, 1], [.72, 1.02, .67]),
      opacity: interpolate(amount, [0, .13, .75, 1], [0, 1, 1, 0]),
    }} />
  );
}

function SceneCaption({ language, scene }: { language: Language; scene: SceneTiming }) {
  const frame = useCurrentFrame();
  const lines = getCaptions(language, scene.beat);
  if (!lines.length || frame < scene.lead || frame > scene.lead + scene.speech + 10) return null;
  const elapsed = Math.max(0, frame - scene.lead);
  const lengths = lines.map((line) => line.length);
  const total = lengths.reduce((sum, length) => sum + length, 0);
  const textOffset = Math.min(total - 1, elapsed / scene.speech * total);
  let remaining = textOffset;
  const current = lengths.findIndex((length) => {
    remaining -= length;
    return remaining < 0;
  });
  return <div className="film-caption"><span>{lines[Math.max(current, 0)]}</span></div>;
}

function Cover({ language, scene }: { language: Language; scene: SceneTiming }) {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const entrance = progress(frame, 0, .65 * fps);
  const text = copy[language];
  const intro = scene.beat === "intro";
  const bridge = scene.beat === "bridge" || scene.beat === "ja-bridge";
  const bridgeHeadline = language === "ja" ? ["同じカフェ。", "日本語でも。"] : ["Same café.", "Now in Arabic."];
  const headline = bridge ? bridgeHeadline : intro ? text.opener : text.ending;
  return (
    <div className="film-cover">
      <div className="film-cover-text" style={{ translate: `0 ${(1 - entrance) * 14}px` }}>
        <h1>{headline[0]}<br /><em>{headline[1]}</em></h1>
        {bridge ? null : intro ? (
          <p>{text.openerNote}</p>
        ) : (
          <>
            <p>{[text.labels.latte, text.labels.iced, text.labels.oat].join(" · ")}</p>
            <span className="film-order-again">{text.another}</span>
            {language === "ar" && <small className="film-credit" lang="en" dir="ltr">Voices by ElevenLabs</small>}
            {language === "ja" && <small className="film-credit">音声制作：ElevenLabs</small>}
          </>
        )}
      </div>
      <Garden portrait="iced" show={entrance} large />
    </div>
  );
}

function InCafe({ language, scene, beat }: { language: Language; scene: SceneTiming; beat: Choice }) {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const { step } = board[beat];
  const text = copy[language];
  const aim = scene.lead + scene.speech + Math.round((scene.combined ? .10 : .16) * fps);
  const flightSeconds = scene.combined ? 1.10 : 1.38;
  const flight = progress(frame, aim, aim + flightSeconds * fps);
  const landed = frame >= aim + (flightSeconds - .08) * fps;
  const exit = scene.duration - .32 * fps;
  const titleIn = progress(frame, 0, .25 * fps);
  const titleOut = progress(frame, exit, exit + .22 * fps);
  const artStep = step + Number(landed);
  const portrait = artStep === 0 ? "cafe" : artStep === 1 ? "latte" : "iced";
  return (
    <>
      <div className="film-workbench">
        <div className="film-builder">
          <OrderProgress language={language} step={step} />
          <div style={{ opacity: titleIn * (1 - titleOut), translate: `0 ${12 * (1 - titleIn) - 12 * titleOut}px` }}>
            <h1>{text.headings[beat][0]} <em>{text.headings[beat][1]}</em></h1>
            <Waveform scene={scene} frame={frame} />
          </div>
          <ChoiceGrid language={language} beat={beat} amount={flight} landed={landed} frame={frame} exit={exit} fps={fps} />
        </div>
        <aside>
          <Garden portrait={portrait} show={progress(frame, 0, .35 * fps)} />
          <CupSummary language={language} step={artStep} />
        </aside>
      </div>
      {flight > 0 && flight < 1 && <Flight language={language} beat={beat} amount={flight} />}
    </>
  );
}

function Scene({ language, scene, audioBase }: {
  language: Language; scene: SceneTiming; audioBase?: string;
}) {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const { beat } = scene;
  const bridge = beat === "bridge";
  const leave = isChoice(beat) || beat === "outro" ? 0 : progress(frame, scene.duration - .18 * fps, scene.duration);
  return (
    <AbsoluteFill className={`film film--${language}${bridge ? " film--bridge" : ""}`}
      lang={bridge ? "en-US" : { en: "en-US", ar: "ar-LB", ja: "ja" }[language]} dir={language === "ar" && !bridge ? "rtl" : "ltr"}>
      <div className="film-body" style={{ opacity: 1 - leave }}>
        <Header language={language} />
        {isChoice(beat) ? <InCafe language={language} scene={scene} beat={beat} /> : <Cover language={language} scene={scene} />}
        <SceneCaption language={language} scene={scene} />
      </div>
      {scene.src && (
        <Sequence from={scene.lead} durationInFrames={scene.speech} layout="none" name="Voice">
          <Audio src={audioBase ? new URL(scene.src, audioBase).href : staticFile(scene.src)} />
        </Sequence>
      )}
    </AbsoluteFill>
  );
}

export type FilmProps = { language?: Language; audioBase?: string };
export function CafeFilm({ language, audioBase }: FilmProps) {
  const { fps } = useVideoConfig();
  return (
    <AbsoluteFill className="film">
      {getFilmChapters(language, fps).map(({ language: lang, scenes, start }) => (
        scenes.map((scene) => (
          <Sequence key={`${lang}-${scene.beat}`} from={start + scene.start} durationInFrames={scene.duration}
            name={`${lang.toUpperCase()} · ${scene.beat}`} premountFor={fps}>
            <Scene language={lang} scene={scene} audioBase={audioBase} />
          </Sequence>
        ))
      ))}
    </AbsoluteFill>
  );
}
