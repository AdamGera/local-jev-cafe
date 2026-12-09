# Work on the café

The café runs on a Mac with Apple Silicon. The release checks use macOS 26 and Python 3.12. The browser interface is served by the same local process as the decision model, so a working checkout needs the Python environment even if you plan to order by clicking.

## Run it

From the repository root:

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
./run.sh
```

Open [localhost port 8765](http://127.0.0.1:8765/) and wait for the server to finish starting. The first start downloads the revision pinned in `server.py` from Hugging Face. Once it is cached, `HF_HUB_OFFLINE=1 ./run.sh` can start it without checking the Hub.

| Setting | Default | What it changes |
| --- | --- | --- |
| `COFFEE_PYTHON` | `.venv/bin/python` | Python interpreter used by the launcher |
| `COFFEE_HOST` | `127.0.0.1` | Address the launcher binds to |
| `PORT` | `8765` | HTTP and WebSocket port |

The JavaScript, fonts, and illustrations load from the app. The café runs on Jev, and the walkthrough uses prerecorded ElevenLabs audio. Speech goes to the machine running the café, and inference takes place on that machine. The app keeps audio buffers and orders in memory and sends the browser menu state. A disconnected session loses its order.

## What happens after you speak

1. `static/voice.js` captures mic input. The worklet in `static/pcm-worklet.js` resamples to mono 16 kHz PCM. The sketch is drawn from the captured samples.
2. The browser sends 160 ms batches over `/ws`. Silero VAD scores each batch in 32 ms frames and a pause marks the end of an utterance.
3. For Japanese, Whisper Small on MLX identifies the spoken words, and `japanese.py` matches one affirmative request to a choice or command for the current screen. The server gives Qwen-Audio-3.1-Jev-Tiny the audio and the question for the current step, or asks it to confirm the Japanese match. MLX-VLM runs its Choice head through MLX. The server uses the returned scores and its acceptance rules to decide whether to update the order.
4. The browser receives a snapshot and renders the same state for spoken or clicked choices. The server owns the recipe rules, Back, Undo, and starting another cup.

`GET /api/menu` exposes the locale labels, canonical option IDs, and recipes. Use `/ws?lang=en`, `/ws?lang=ar`, or `/ws?lang=ja` to send little-endian float32 audio and JSON control messages. Use `snapshot()` and `websocket_endpoint()` in [server.py](../server.py) as the reference for state and message shapes.

## Test it

```sh
.venv/bin/python -m unittest discover -s tests -v
```

The suite exercises every valid recipe in all three languages and uses controlled scores for voice decisions. It can run with an empty model cache. GitHub Actions runs the same checks on Apple Silicon.

For a browser smoke test, choose a language and build a cup with the mic. Try an iced drink with a milk choice, use Back or Undo, then say “Build another cup” in English, “حضّر كوبًا آخر” in Arabic, or “もう一杯作る” in Japanese from the finished screen. Confirm the new order starts in the same language, then repeat with buttons. Test low-confidence or unrelated speech when changing prompts. Test microphone access through localhost or HTTPS.

## Host the app

Use `./run.sh` on the Apple Silicon host for the voice café. If another device should use it, put the app behind an HTTPS reverse proxy that forwards the same-origin `/ws` upgrade. The microphone recordings then travel from that device to your Mac. The experiment has no account system, and its default loopback binding is suitable for trying it on one machine. Review the [checkpoint terms](third-party.md) before adopting it commercially.

The question mark in the header opens the [40-second English, Japanese, and Arabic demo](../demo/local-jev-cafe.mp4) or the [Japanese demo](../demo/local-jev-cafe-ja.mp4) for 日本語. Keep both MP4s with the checkout when hosting the app. See the [film guide](../demo/README.md) for the animation source, replay, and render commands.
