import { Composition } from "remotion";
import { CafeFilm } from "./Composition";
import { getDuration, video } from "./timeline";

export const RemotionRoot: React.FC = () => (
  <>
    <Composition id="LocalJevCafe" component={CafeFilm} durationInFrames={getDuration()} {...video} />
    <Composition id="LocalJevCafe-English" component={CafeFilm} durationInFrames={getDuration("en")} defaultProps={{ language: "en" }} {...video} />
    <Composition id="LocalJevCafe-Arabic" component={CafeFilm} durationInFrames={getDuration("ar")} defaultProps={{ language: "ar" }} {...video} />
    <Composition id="LocalJevCafe-Japanese" component={CafeFilm} durationInFrames={getDuration("ja")} defaultProps={{ language: "ja" }} {...video} />
  </>
);
