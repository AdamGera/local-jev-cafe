# Hear the café take an order

The full film starts in English, then asks for the same drink in Lebanese Arabic. The browser player lets you play either chapter on its own. It runs from static files with the recorded voices and captions, so it works without an Apple Silicon Mac or a microphone.

## Play or build

From this directory, with Node 22.21.1 or newer from a supported LTS line:

```sh
npm ci
npm run dev
```

Use `npm run build` for the static site in `dist/`. Serve that directory over HTTP at the root of a site or under a subpath.

[Watch or download the film](local-jev-cafe.mp4)

## Take the film apart

Both chapters use the same Remotion composition in `src/Composition.tsx`. Timings come from the recorded audio and the waveform is drawn from the actual order clips. To replace a take, put its MP3 in `public/audio` under the same name, update `src/captions.ts` when the words change, and run `npm run sync-audio` with FFmpeg on your path. Then use `npm run studio` to preview the timeline and `npm run render` to rebuild the film.

Want to see the real model make the choices? Start the café and run `.venv/bin/python demo/replay.py` from the repository root. It feeds the same six ElevenLabs order clips to the local voice service and checks the result in both languages.

## Credits

Chris narrates in American English and orders the English drink. Yasmine orders the Arabic drink in Lebanese Arabic. Both voices are generated with ElevenLabs. The film, generated audio, and illustrations are credited separately from the MIT-licensed source. See the [repository license](../LICENSE) and [third-party notices](../docs/third-party.md).

The editor and browser player use Remotion under its separate [licensing terms](https://www.remotion.dev/license).
