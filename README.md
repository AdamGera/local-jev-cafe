# Local Jev Cafe

## A coffee menu you can talk to.

Say “latte.” Say “iced.” Say “oat milk.” Each time you speak, the cup on screen changes. If you change your mind, say “Go back.” When you’re ready for another, say “Build another cup.” The café takes orders in English and Arabic, and every choice is a button, too.

The whole thing runs on an Apple Silicon Mac. **No per-order API bill.** You’ll have to make the actual coffee yourself.

<img src="static/illustrations/latte-iced.png" width="250" alt="Hand-drawn iced latte from the Local Jev Cafe menu">

## Here’s what that sounds like.

The same iced oat latte, twice. The English narrator orders first, then hands the mic to a Lebanese Arabic speaker. Follow the words, the waveform, and the cup as it comes together.

[Run the interactive walkthrough](demo/README.md) · [Watch or download the video](demo/local-jev-cafe.mp4)

The walkthrough uses voices made with ElevenLabs. Want to see how the model handles those same recordings? Start the café, put FFmpeg on your `PATH`, and run `.venv/bin/python demo/replay.py`. [Live replay script](demo/replay.py)

## Give local models the first shot.

We believe in open models and in doing more work on the devices people already own. We built a café because ordering a coffee is a small, ordinary thing with plenty of ways to go wrong. Someone says “soy” and the model hears “oat.” Someone else changes their mind halfway through.

That’s what we’re here to learn. How small a model can handle the job? How quickly can it respond? When should it ask you to try again? We’re sharing the code so you can run it, see where it gets confused, and take what you learn into your own product.

## How does it work?

Your browser draws the waveform from the sound you just made and sends that audio to the Mac running the café. Silero helps find the bits with speech. The app uses the pause at the end to decide when to hand the clip to the model. Audio is buffered in memory. [Silero VAD](https://github.com/snakers4/silero-vad)

Jev-Tiny listens to the clip and picks from the choices for the current step. A clear match moves the order along. If it can’t tell what you meant, you can say it again or tap the choice. MLX runs the model on Apple Silicon. [Qwen-Audio-Jev](https://qwenaudio.github.io/qwen-audio-jev/) · [Jev-Tiny model card](https://huggingface.co/FunAudioLLM/Qwen-Audio-3.1-Jev-Tiny) · [MLX](https://github.com/ml-explore/mlx)

## Open the café on your Mac.

The café is tested on Apple Silicon with macOS 26 and Python 3.12. You’ll need an internet connection for the first setup. Run the following commands from the project folder.

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
./run.sh
```

The first run downloads and caches the pinned Jev-Tiny checkpoint from Hugging Face. Once the server is ready, open the café, choose a language, and press the mic. Speak one choice at a time as each screen appears. [Open Local Jev Cafe](http://127.0.0.1:8765/)

## Poke around.

Start with `menu.py` for recipes and the words the model listens for. `server.py` handles audio and keeps track of the order. `static/` is the café you see in the browser. `demo/` has the walkthrough and its source.

Changing a drink, adding a phrase, or adapting the app to a different menu? The tests cover recipes, choices, and the order flow in both languages. They run without downloading the model.

```sh
.venv/bin/python -m unittest discover -s tests
```

[Development and hosting](docs/development.md) · [Working with coding agents](AGENTS.md)

## A word on licenses.

The MIT License covers this project’s original code. The fonts, illustrations, demo audio and video have separate terms described in the third-party notices. [MIT License](LICENSE) · [Third-party notices](docs/third-party.md)

The Jev-Tiny weights are downloaded separately under CC BY-NC-SA 4.0. That license restricts commercial use of the checkpoint. For a commercial deployment, use a model with terms that cover your use or obtain permission from the model’s rights holder. [Model terms](https://huggingface.co/FunAudioLLM/Qwen-Audio-3.1-Jev-Tiny#license)
