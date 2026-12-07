# Hear the café take an order

The 40-second film starts in English, then shows the same iced oat latte ordered in Lebanese Arabic. Watch it from the question mark in the café header or open the MP4 directly.

[Watch or download the film](local-jev-cafe.mp4)

## Take the film apart

From this directory, with Node 22.21.1 or newer from a supported LTS line:

```sh
npm ci
npm run studio
```

Both chapters use the same Remotion composition in `src/Composition.tsx`. Timings come from the recorded audio and the waveform is drawn from the actual order clips. To replace a take, put its MP3 in `public/audio` under the same name, update `src/captions.ts` when the words change, and run `npm run sync-audio` with FFmpeg on your path. Run `npm run render` to rebuild the film.

When the opening shot changes, export a clean frame to `../static/film-poster.jpg`. The café popup and repository README share that poster.

Want to see the real model make the choices? Start the café and run `.venv/bin/python demo/replay.py` from the repository root. It feeds the same six ElevenLabs order clips to the local voice service and checks the result in both languages.

## Credits

Chris narrates in American English and orders the English drink. Yasmine orders the Arabic drink in Lebanese Arabic. Both voices are generated with ElevenLabs. The film, generated audio, and illustrations are credited separately from the MIT-licensed source. See the [repository license](../LICENSE) and [third-party notices](../docs/third-party.md).

The editor and renderer use Remotion under its separate [licensing terms](https://www.remotion.dev/license).
