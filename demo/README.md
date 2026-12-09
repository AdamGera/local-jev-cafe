# Hear the café take an order

The 40-second film starts in English, switches to Japanese, and ends in Lebanese Arabic. Each speaker orders the same iced oat latte. Watch it from the question mark in the café header or open the MP4 directly.

The separate Japanese film follows the same order with Japanese narration, menu, and captions. Select 日本語 in the café to watch that cut.

[English, Japanese, and Lebanese Arabic film](local-jev-cafe.mp4) · [Japanese film](local-jev-cafe-ja.mp4)

## Take the film apart

From this directory, with Node 22.21.1 or newer from a supported LTS line:

```sh
npm ci
npm run studio
```

Both films use the same Remotion composition in `src/Composition.tsx`. Timings come from the recorded audio and the waveform is drawn from the actual order clips. To replace a take, put its MP3 in `public/audio` under the same name, update `src/captions.ts` when the words change, and run `npm run sync-audio` with FFmpeg on your path. Run `npm run render` for the three-language film or `npm run render:ja` for Japanese.

When an opening shot changes, export a clean frame to `../static/film-poster.jpg` or `../static/film-poster-ja.jpg`. The café popup uses the poster for its selected film.

Want to see the real model make the choices? Start the café and run `.venv/bin/python demo/replay.py` from the repository root. It feeds the nine ElevenLabs order clips to the local voice service and checks the result in all three languages.

## Credits

Chris narrates in American English and orders the English drink. Yasmine orders the Arabic drink in Lebanese Arabic. Kyon narrates and orders in standard Japanese. All three voices are generated with ElevenLabs. The film, generated audio, and illustrations are credited separately from the MIT-licensed source. See the [repository license](../LICENSE) and [third-party notices](../docs/third-party.md).

The editor and renderer use Remotion under its separate [licensing terms](https://www.remotion.dev/license).
