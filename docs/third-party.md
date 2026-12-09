# Third-party notices

## Model and runtime

The café downloads **Qwen-Audio-3.1-Jev-Tiny** separately from FunAudioLLM at the revision pinned in [server.py](../server.py). The model weights remain subject to **CC BY-NC-SA 4.0**, including the noncommercial terms. Review the upstream terms or obtain suitable permission before using it commercially. [Model card](https://huggingface.co/FunAudioLLM/Qwen-Audio-3.1-Jev-Tiny) · [License terms](https://creativecommons.org/licenses/by-nc-sa/4.0/)

For Japanese speech, the café downloads an MLX conversion of **Whisper Small** at the pinned revision in [server.py](../server.py). Whisper’s code and model weights are available under the MIT license. [Whisper license](https://github.com/openai/whisper/blob/main/LICENSE) · [MLX checkpoint](https://huggingface.co/mlx-community/whisper-small-mlx)

**Silero VAD** helps the café locate spoken phrases. The `silero-vad-lite` package includes the Silero model and native ONNX Runtime, with their notices in its distribution. [Silero VAD](https://github.com/snakers4/silero-vad) · [Silero VAD Lite](https://github.com/daanzu/py-silero-vad-lite) · [ONNX Runtime](https://onnxruntime.ai/)

**MLX-VLM** exposes the model’s Choice head and **MLX** runs the model on Apple Silicon. Python dependency versions are listed in [requirements.txt](../requirements.txt). Installed packages carry their own notices. [MLX-VLM](https://github.com/Neywa-Labs/mlx-vlm) · [MLX](https://github.com/ml-explore/mlx)

## Typography and demo media

Cormorant, Amiri, Noto Sans Arabic, and Noto Serif JP are distributed under the SIL Open Font License 1.1. Their original copyright notices and license texts accompany the font files. [Cormorant notice](../static/fonts/Cormorant-OFL.txt) · [Amiri notice](../static/fonts/Amiri-OFL.txt) · [Noto Sans Arabic notice](../static/fonts/Noto-OFL.txt) · [Noto Serif JP notice](../static/fonts/NotoSerifJP-OFL.txt)

The [MIT license](../LICENSE) applies to the project’s original source code and documentation. The bundled typefaces remain under their own licenses. The checkpoint, illustrations, and generated walkthrough audio and video are outside the MIT grant. The [demo credits](../demo/README.md) document its generated voice tracks and video.
