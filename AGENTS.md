# Working on Local Jev Cafe

Local Jev Cafe is a small voice-ordering experiment. Keep the café runnable on an Apple Silicon Mac with the existing `./run.sh` entry point. The web app uses plain HTML, CSS, and JavaScript. The video demo in `demo/` has its own Node tooling.

## Where to work

- `menu.py` defines recipes, stable choice IDs, English, Arabic, and Japanese labels, and the questions the decision model receives.
- `japanese.py` matches one Japanese spoken request against the active recipe and its aliases, before Jev confirms the audio.
- `server.py` owns the WebSocket, in-memory order state, voice activity detection, and local model runner.
- `static/` holds the café UI, translations, microphone pipeline, typefaces, and illustrations.
- `tests/test_menu.py` covers recipe rules, order state, and the voice decisions the UI depends on.
- `demo/` holds the film, its animation source, and the recorded voices. The café plays the checked-in MP4 from the header. Refer to the demo’s README before modifying assets or rendering.

## Changes that touch orders or voice

- Use the same option IDs for mouse, keyboard, touch, and model decisions. Validate choices against the active recipe and step on the server.
- Add or revise English, Arabic, and Japanese labels and voice prompts together. Keep right-to-left layout and accessible control names intact.
- Keep typed choices available while voice is idle or unavailable. Treat “no clear match” as a normal result and keep the order in place.
- Produce a waveform from captured samples. Keep microphone audio and orders in memory in the application.
- When adjusting voice prompts or acceptance thresholds, verify representative spoken positives, confusing near-matches, and refusals in each language with the actual model.

## Verify before handing off

Run `.venv/bin/python -m unittest discover -s tests -v` from the repository root. Follow the [development guide](docs/development.md) for the browser smoke test and the [third-party notices](docs/third-party.md) for model and media terms. Before changing an asset, confirm its source and terms travel with it.
