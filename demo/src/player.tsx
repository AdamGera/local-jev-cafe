import { useState } from "react";
import { createRoot } from "react-dom/client";
import { Player } from "@remotion/player";
import { CafeFilm } from "./Composition";
import type { Language } from "./captions";
import { getDuration, video } from "./timeline";
import "./player.css";

const chapters = [
  { id: "both", label: "Full film", lang: "en" },
  { id: "en", label: "English", lang: "en" },
  { id: "ar", label: "العربية", lang: "ar" },
] as const;
type Chapter = typeof chapters[number]["id"];

function Demo() {
  const [chapter, setChapter] = useState<Chapter>("both");
  const language: Language | undefined = chapter === "both" ? undefined : chapter;

  return (
    <main className="watch">
      <header className="watch-intro">
        <span className="watch-brand">Local Jev Cafe</span>
        <h1>Say what you <em>want.</em></h1>
        <p>Watch the same iced oat latte come together twice. First in English, then in Lebanese Arabic.</p>
      </header>
      <section aria-label="Café demo film">
        <div className="watch-chapters" role="group" aria-label="Choose a chapter">
          {chapters.map((item) => (
            <button type="button" key={item.id} lang={item.lang} aria-pressed={chapter === item.id}
              onClick={() => setChapter(item.id)}>{item.label}</button>
          ))}
        </div>
        <div className="watch-film">
          <Player key={chapter} component={CafeFilm} inputProps={{ language, audioBase: new URL(".", document.baseURI).href }} durationInFrames={getDuration(language)}
            fps={video.fps} compositionWidth={video.width} compositionHeight={video.height}
            controls spaceKeyToPlayOrPause showVolumeControls showPlaybackRateControl moveToBeginningWhenEnded={false}
            style={{ width: "100%", display: "block", aspectRatio: "16 / 9" }}
            clickToPlay doubleClickToFullscreen />
        </div>
      </section>
      <footer className="watch-footer">
        <p>Animated walkthrough. The real café understood all six spoken choices on-device.</p>
        <p>Voices by <a href="https://elevenlabs.io/">ElevenLabs</a>. <a href="./local-jev-cafe.mp4" download>Download the film</a>.</p>
      </footer>
    </main>
  );
}

const mount = document.getElementById("demo");
if (!mount) throw new Error("Demo mount is missing");
createRoot(mount).render(<Demo />);
