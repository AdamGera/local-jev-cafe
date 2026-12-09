import asyncio
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
import json
import logging
import time
from pathlib import Path
from typing import Any

import numpy as np
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from huggingface_hub import snapshot_download
from huggingface_hub.errors import HfHubHTTPError, LocalEntryNotFoundError
from httpx import RequestError
from mlx_vlm import load, predict
from silero_vad_lite import SileroVAD

from japanese import japanese_prompt, match_japanese_request
from menu import (
    AR_DAIRY_MILK, BACK_OPTION_ID, EN_MILK_IDS, LOCALES, NEW_CUP_OPTION_ID, NONE_OPTION_ID, STEP_ORDER, VOICE_COMMANDS,
    arabic_milk_questions, available_options, back_question, choice_question, completion_question, english_milk_questions,
    english_request_question, new_cup_confirmation, public_menu, temperature_questions, verify_choice_question,
    voice_question,
)

SAMPLE_RATE = 16000
CHUNK_SAMPLES = 2560  # 160 ms at 16 kHz (= 5 exact Silero VAD frames of 512 samples)
SILERO_FRAME_SAMPLES = 512
MAX_WINDOW_SECONDS = 3.5
MAX_WINDOW_SAMPLES = int(MAX_WINDOW_SECONDS * SAMPLE_RATE)

# Always-on rolling pre-roll buffer + Silero VAD (~0.3 ms/chunk CPU) for non-speech rejection & clean word cutting
SILERO_SPEECH_THRESHOLD = 0.45   # Silero frame probability to count as human speech (noise <= 0.10, voice ~0.99)
SILERO_MIN_SPEECH_FRAMES = 3     # >= 96 ms of real human speech required in a segment (rejects clicks/claps/knocks)
SILERO_MIN_PEAK_PROB = 0.55      # peak Silero speech probability required before spotlight/confirm
PRE_ROLL_CHUNKS = 1              # 160 ms always-on pre-roll before speech onset so single words are never clipped
CUT_SILENCE_CHUNKS = 3           # wait for 480 ms of quiet before deciding
BACKGROUND_TAIL_CHUNKS = 5       # wait longer when quieter background voices keep Silero active
BACKGROUND_RMS_RATIO = 0.38      # treat a sustained drop of about 8 dB as a return to the room level
RETRY_NOISE_FLOOR_RATIO = 0.04   # skip the filtered retry when the tail is effectively silent
RETRY_LOW_CUT_HZ = 280          # reduce rumble and fan noise on one retry
UNDO_SECONDS = 6


MODEL_REPO = "FunAudioLLM/Qwen-Audio-3.1-Jev-Tiny"
MODEL_REVISION = "63057b786f90c0faf5a98ffaa285e05c9bb76a5d"
JAPANESE_MODEL_REPO = "mlx-community/whisper-small-mlx"
JAPANESE_MODEL_REVISION = "45f3915923c7a79a5a5b5a7d909d39aeb0e5630e"
logger = logging.getLogger(__name__)


class JevEngine:
    """Single-thread MLX worker wrapper around Qwen-Audio-3.1-Jev-Tiny on Apple Silicon."""

    def __init__(self) -> None:
        self.executor = ThreadPoolExecutor(max_workers=1, thread_name_prefix="mlx-jev")
        self.model = None
        self.processor = None
        self.load_ms = 0.0
        self.japanese_model_path = None

    def _load_model_sync(self) -> None:
        t0 = time.perf_counter()
        try:
            ckpt = snapshot_download(MODEL_REPO, revision=MODEL_REVISION, local_files_only=True)
        except Exception:
            ckpt = snapshot_download(MODEL_REPO, revision=MODEL_REVISION)
        self.model, self.processor = load(ckpt)
        warmup_wave = np.zeros(CHUNK_SAMPLES * 2, dtype=np.float32)
        spec, _ = voice_question("drink", "en", available_options("drink", None))
        predict(self.model, self.processor, None, {"choice": spec}, audio=[warmup_wave])
        self.load_ms = (time.perf_counter() - t0) * 1000.0
        print(f"[JevEngine] Ready in {self.load_ms:.0f} ms")

    def load_model(self) -> None:
        self.executor.submit(self._load_model_sync).result()

    async def run(self, fn, *args):
        loop = asyncio.get_running_loop()
        return await loop.run_in_executor(self.executor, fn, *args)

    def _scores(self, questions, audio_window):
        response = predict(self.model, self.processor, None, questions, audio=[audio_window])
        return {name: answer["probabilities"] for name, answer in response["answers"].items()}

    def decide(self, step_id, language, options, audio_window, check_back=False):
        if language == "ja":
            return self.decide_japanese(step_id, options, audio_window, check_back)
        if step_id is None:
            return self.decide_after_completion(language, audio_window, check_back)

        questions = {}
        labels = {}
        if step_id == "drink":
            question, labels = voice_question(step_id, language, options)
            questions["choice"] = question
        elif step_id == "temp":
            questions, labels = temperature_questions(language)
        elif step_id == "milk":
            if language == "ar":
                questions, groups, labels = arabic_milk_questions()
            else:
                questions = english_milk_questions()
        if language == "en" and step_id in ("drink", "temp"):
            questions["intent"] = english_request_question(step_id)
        if check_back:
            questions["command"] = back_question(language)
        if not questions:
            return None

        scores = self._scores(questions, audio_window)
        if check_back and scores["command"][VOICE_COMMANDS[language]["back"][0]] >= .76:
            return BACK_OPTION_ID
        if step_id == "milk":
            candidate = (
                arabic_milk_choice(scores, groups, labels)
                if language == "ar" else english_milk_choice(scores)
            )
            return candidate if any(opt["id"] == candidate for opt in options) else None

        choice = scores["choice"]
        winner, strength, margin = leading_choice(choice)
        candidate = labels.get(winner)
        other_led = step_id == "drink" and language == "ar" and candidate == NONE_OPTION_ID
        if other_led:
            alternate = max((key for key, value in labels.items() if value != NONE_OPTION_ID), key=choice.get)
            if choice[alternate] < .25 or strength - choice[alternate] > .12:
                return None
            candidate = labels[alternate]
        elif candidate is None or candidate == NONE_OPTION_ID:
            return None

        ambiguous_drink = False
        if step_id == "temp":
            confirmed, check_strength, check_margin = leading_choice(scores["check"])
            if strength < .50 or check_strength < .50 or confirmed != winner or margin + check_margin < .40:
                return None
        elif language == "en":
            if strength < .72 or margin < .32:
                return None
        elif not other_led:
            if strength < .32 or margin < .08:
                return None
            ambiguous_drink = strength < .49 or margin < .32

        if language == "en":
            intent = scores["intent"]
            if max(intent["Declined"], intent["Undecided"]) > .50:
                return None

        display_name = next(opt["label"][language] for opt in options if opt["id"] == candidate)
        verifier = verify_choice_question(display_name, language)
        verification = self._scores({"verify": verifier}, audio_window)["verify"]
        rejected, other = ("No", "Else") if language == "en" else ("رفض", "آخر")
        if verification[rejected] >= .74 or verification[other] >= .65:
            return None
        if other_led and verification["طلب"] < .90:
            return None
        if ambiguous_drink and verification["طلب"] < .80:
            return None
        if step_id == "drink":
            servings = available_options("temp", candidate)
            if len(servings) == 1:
                temperature_prompts, temperature_labels = temperature_questions(language)
                temperature_scores = self._scores(temperature_prompts, audio_window)
                mentioned, score, margin = leading_choice(temperature_scores["choice"])
                confirmed, check_score, _ = leading_choice(temperature_scores["check"])
                if (
                    mentioned in temperature_labels and temperature_labels[mentioned] != servings[0]["id"]
                    and score >= .66 and margin >= .30 and confirmed == mentioned and check_score >= .70
                ):
                    return None
        return candidate

    def transcribe_japanese(self, step_id, audio_window):
        from mlx_whisper import transcribe

        if self.japanese_model_path is None:
            try:
                self.japanese_model_path = snapshot_download(
                    JAPANESE_MODEL_REPO,
                    revision=JAPANESE_MODEL_REVISION,
                    allow_patterns=["config.json", "weights.npz"],
                    local_files_only=True,
                )
                # A cached snapshot can exist before its weights are downloaded.
                if not (Path(self.japanese_model_path) / "weights.npz").is_file():
                    self.japanese_model_path = None
            except LocalEntryNotFoundError:
                pass
            if self.japanese_model_path is None:
                try:
                    self.japanese_model_path = snapshot_download(
                        JAPANESE_MODEL_REPO,
                        revision=JAPANESE_MODEL_REVISION,
                        allow_patterns=["config.json", "weights.npz"],
                    )
                except (HfHubHTTPError, RequestError, OSError):
                    logger.warning("Japanese speech model is unavailable. Check access to Hugging Face.")
                    return ""
        result = transcribe(
            audio_window, path_or_hf_repo=self.japanese_model_path, language="ja", temperature=0,
            initial_prompt=japanese_prompt(step_id), condition_on_previous_text=False, without_timestamps=True,
        )
        return result["text"]

    def decide_japanese(self, step_id, options, audio_window, check_back):
        phrase = self.transcribe_japanese(step_id, audio_window)
        match = match_japanese_request(phrase, step_id, options, check_back)
        if match is None:
            return None
        candidate, aliases = match
        verification = choice_question("Does the speaker request the specific option in audio_0 in Japanese?", {
            "Yes": "The speaker chooses or asks for " + aliases,
            "No": "The speaker explicitly rejects " + aliases,
            "Other": "The speaker talks about something different or asks for another option.",
        })
        words = choice_question("Which phrase did you actually hear in the Japanese audio_0?", {
            "Match": aliases,
            "Other": "Different words or background noise.",
        })
        scores = self._scores({"verify": verification, "words": words}, audio_window)
        # The transcription already matches a single affirmative request. For
        # short phrases, Jev can check the words directly when intent is unclear.
        return candidate if scores["verify"]["Yes"] >= .55 or scores["words"]["Match"] >= .84 else None

    def decide_after_completion(self, language, audio_window, check_back):
        question, commands = completion_question(language)
        confirmation, confirmed_cup = new_cup_confirmation(language)
        questions = {"completion": question, "confirm_cup": confirmation}
        if check_back:
            questions["command"] = back_question(language)
        scores = self._scores(questions, audio_window)
        winner, strength, margin = leading_choice(scores["completion"])
        command = commands.get(winner)

        # A new cup discards the finished order. Require agreement before clearing it.
        intent_floor, confirmation_floor = (.62, .75) if language == "ar" else (.70, .50)
        if (command == NEW_CUP_OPTION_ID and strength >= intent_floor and margin >= .35
                and scores["confirm_cup"][confirmed_cup] >= confirmation_floor):
            return NEW_CUP_OPTION_ID
        if check_back:
            back_label = VOICE_COMMANDS[language]["back"][0]
            back_score = scores["command"][back_label]
            if (command == BACK_OPTION_ID and back_score >= .76) or (command and back_score >= .88):
                return BACK_OPTION_ID
        return None


def leading_choice(scores):
    (winner, strength), (_, runner_up) = sorted(scores.items(), key=lambda entry: entry[1], reverse=True)[:2]
    return winner, strength, strength - runner_up


def filter_noisy_phrase(audio: np.ndarray) -> np.ndarray:
    """Attenuate low frequencies without changing the phrase or recording length."""
    frequencies = np.fft.rfftfreq(audio.size, 1 / SAMPLE_RATE)
    gain = np.minimum(1.0, (frequencies / RETRY_LOW_CUT_HZ) ** 2)
    return np.fft.irfft(np.fft.rfft(audio) * gain, n=audio.size).astype(np.float32)


def english_milk_choice(scores):
    route, strength, _ = leading_choice(scores["route"])
    black = scores["black"]["Black"]
    black_route = scores["route"].get("Black", 0)
    if black_route >= .25 and black >= .85:
        return "No milk"
    words = scores["plain_words"]
    if words["Black"] >= .80 and black >= .94 and black_route >= .10:
        return "No milk"
    if (
        max(words["No milk"], words["Without milk"]) >= .92
        and scores["milk_presence"]["No milk"] >= .83
        and scores["route"]["Other"] >= .55 and scores["route"]["Dairy"] <= .25
    ):
        return "No milk"

    plant, plant_strength, plant_margin = leading_choice(scores["plant"])
    ingredient = max(scores["ingredient"], key=scores["ingredient"].get)
    alias, alias_strength, alias_margin = leading_choice(scores["plant_alias"])
    if (
        alias == "Soya" and alias_strength >= .40 and alias_margin >= .08
        and scores["soy_oat"]["Soy"] >= .74 and scores["route"]["Dairy"] < .78
    ):
        return "Soy milk"
    if plant != "Other" and plant_strength >= .66 and plant_margin >= .24:
        if ingredient == plant or alias == ("Soya" if plant == "Soy" else plant):
            return EN_MILK_IDS.get(plant)

    dairy, dairy_strength, dairy_margin = leading_choice(scores["dairy"])
    if (
        route == "Dairy" and strength >= .76
        and dairy != "Other" and dairy_strength >= .54 and dairy_margin >= .21
        and (strength >= .86 or scores["black"]["With milk"] >= .30)
    ):
        return EN_MILK_IDS.get(dairy)
    return None


def arabic_milk_choice(scores, groups, labels):
    category, confidence, route_margin = leading_choice(scores["route"])
    clear_route = confidence >= .52 and route_margin >= .14
    if clear_route and category == groups["black"]:
        return "No milk"

    dairy_route = scores["route"][groups["dairy"]]
    plant_route = scores["route"][groups["plant"]]
    group = next((name for name in ("plant", "dairy") if groups[name] == category), None)
    if group is None:
        return None

    group_scores = scores[group]
    winner, strength, margin = leading_choice(group_scores)
    pair = scores["pair"]
    plant_scores = scores["plant"]
    # Verify close oat/soy matches with the narrower ingredient question.
    pair_winner = max(pair, key=pair.get)
    if pair_winner in ("شوفان", "صويا") and pair[pair_winner] >= .74:
        if group == "plant" and winner == pair_winner and confidence >= .43 and route_margin >= .09:
            return labels[pair_winner]
        if (
            plant_route >= .37 and abs(dairy_route - plant_route) <= .10
            and pair[pair_winner] >= .87 and plant_scores[pair_winner] >= .25
            and max(plant_scores.values()) - plant_scores[pair_winner] <= .06
        ):
            return labels[pair_winner]
    if clear_route and strength >= .60 and margin >= .28:
        return labels.get(winner)
    if group == "plant" and winner not in labels and dairy_route >= .32:
        dairy, dairy_strength, dairy_margin = leading_choice(scores["dairy"])
        if dairy_strength >= .90 and dairy_margin >= .50:
            return labels.get(dairy)
    if group == "dairy" and dairy_route >= .65:
        alias, alias_strength, alias_margin = leading_choice(scores["dairy_words"])
        ingredient = {"كامل": "Whole milk", "منزوع الدسم": "Skim milk", "بدون لاكتوز": "Lactose-free milk"}.get(alias)
        if ingredient and alias_strength >= .66 and alias_margin >= .48:
            key = AR_DAIRY_MILK[ingredient][0]
            if group_scores[key] >= .24:
                return ingredient
    return None


@dataclass
class ChoiceUndo:
    id: int
    expires_at: float
    step: str
    value: str
    previous_order: dict[str, str | None]


class CoffeeOrderSession:
    """One order and one active voice language per WebSocket connection."""

    def __init__(self, engine: JevEngine, language: str | None = None) -> None:
        self.engine = engine
        self.language = language if language in LOCALES else None
        self.silero_vad = SileroVAD(SAMPLE_RATE)
        self.selection_id = 0
        self.undo: ChoiceUndo | None = None
        self.reset_order()

    def _score_silero_chunk(self, chunk: np.ndarray) -> tuple[float, int]:
        """Run Silero VAD across all 512-sample frames in this 160 ms chunk (~0.3 ms on CPU)."""
        max_p = 0.0
        speech_frames = 0
        for off in range(0, chunk.size - SILERO_FRAME_SAMPLES + 1, SILERO_FRAME_SAMPLES):
            frame = np.ascontiguousarray(chunk[off : off + SILERO_FRAME_SAMPLES], dtype=np.float32)
            p = float(self.silero_vad.process(memoryview(frame)))
            if p > max_p:
                max_p = p
            if p >= SILERO_SPEECH_THRESHOLD:
                speech_frames += 1
        return max_p, speech_frames

    def clear_audio_state(self, reset_vad: bool = False) -> None:
        self.pending_pcm = np.zeros(0, dtype=np.float32)
        self.segment_pcm = np.zeros(0, dtype=np.float32)
        self.active_chunks = 0
        self.segment_too_long = False
        self.quiet_chunks = 0
        self.segment_speech_frames = 0
        self.segment_peak_vad = 0.0
        self.segment_peak_rms = 0.0
        self.background_tail = 0
        if reset_vad:
            self.silero_vad.reset()

    def reset_order(self) -> None:
        self.undo = None
        self.order = dict.fromkeys(STEP_ORDER)
        self.active_step = STEP_ORDER[0]
        self.clear_audio_state(reset_vad=True)

    def set_language(self, language: str) -> None:
        if language in LOCALES and language != self.language:
            self.language = language
            self.clear_audio_state(reset_vad=True)

    def editable_steps(self) -> list[str]:
        return [
            step for step in STEP_ORDER
            if (step == self.active_step or self.order[step] is not None)
            and len(available_options(step, self.order["drink"])) > 1
        ]

    def set_step(self, step_id: str) -> None:
        if step_id in self.editable_steps():
            self.undo = None
            self.active_step = step_id
            self.clear_audio_state(reset_vad=True)

    def _lock_choice(self, step_id: str, value: str) -> dict[str, Any]:
        previous_order = dict(self.order)
        if step_id == "drink" and self.order["drink"] != value:
            self.order["temp"] = None
            self.order["milk"] = None
        self.order[step_id] = value
        self.active_step = None
        for step in STEP_ORDER[STEP_ORDER.index(step_id) + 1:]:
            if self.order[step] is not None:
                continue
            options = available_options(step, self.order["drink"])
            if len(options) == 1:
                self.order[step] = options[0]["id"]
            else:
                self.active_step = step
                break
        self.clear_audio_state(reset_vad=True)
        self.selection_id += 1
        self.undo = ChoiceUndo(self.selection_id, time.monotonic() + UNDO_SECONDS, step_id, value, previous_order)
        return self.snapshot(event="selected", selection={"step": step_id, "value": value})

    def previous_step(self) -> str | None:
        pos = STEP_ORDER.index(self.active_step) if self.active_step else len(STEP_ORDER)
        return next((step for step in reversed(STEP_ORDER[:pos]) if step in self.editable_steps()), None)

    def undo_remaining_ms(self) -> int:
        return max(0, int((self.undo.expires_at - time.monotonic()) * 1000)) if self.undo else 0

    def undo_choice(self, selection_id: int) -> dict[str, Any]:
        if not self.undo or selection_id != self.undo.id or not self.undo_remaining_ms():
            return self.snapshot()
        self.order = self.undo.previous_order
        self.active_step = self.undo.step
        self.undo = None
        self.clear_audio_state(reset_vad=True)
        return self.snapshot(event="undo")

    def go_back(self, manual: bool = False) -> dict[str, Any]:
        if not manual and self.undo and self.undo_remaining_ms():
            return self.undo_choice(self.undo.id)
        target = self.previous_step()
        if target:
            self.set_step(target)
        return self.snapshot(event="back")

    def select_manual(self, step_id: str, value: str) -> dict[str, Any]:
        if self.language and step_id == self.active_step and step_id in STEP_ORDER:
            if any(opt["id"] == value for opt in available_options(step_id, self.order["drink"])):
                return self._lock_choice(step_id, value)
        return self.snapshot()

    def snapshot(self, **extra: Any) -> dict[str, Any]:
        remaining_ms = self.undo_remaining_ms()
        undo = None
        if self.undo and remaining_ms:
            undo = {
                "id": self.undo.id,
                "step": self.undo.step,
                "value": self.undo.value,
                "remaining_ms": remaining_ms,
                "duration_ms": UNDO_SECONDS * 1000,
            }
        return {
            "type": "state",
            "language": self.language,
            "active_step": self.active_step,
            "order": dict(self.order),
            "editable": self.editable_steps(),
            "can_go_back": self.previous_step() is not None,
            "options": [opt["id"] for opt in available_options(self.active_step, self.order["drink"])]
            if self.active_step else [],
            "complete": self.active_step is None,
            "undo": undo,
            **extra,
        }

    def _foreground_audio(self, audio: np.ndarray) -> np.ndarray | None:
        """Keep the dominant phrase and its lead-in when the VAD never saw a pause."""
        # The ring buffer can wrap mid-chunk when background speech runs for a while.
        aligned = audio.size % CHUNK_SAMPLES
        blocks = audio[aligned:].reshape(-1, CHUNK_SAMPLES)
        levels = np.sqrt(np.mean(blocks ** 2, axis=1))
        foreground = np.flatnonzero(levels >= self.segment_peak_rms * BACKGROUND_RMS_RATIO)
        if not foreground.size:
            return None
        onset = int(foreground[0])
        if self.segment_too_long and onset < 2:
            return None  # The start of the phrase may have fallen out of the buffer.
        if onset < 2:
            return audio
        return audio[aligned + (onset - 2) * CHUNK_SAMPLES:]

    def process_pcm(self, incoming: np.ndarray) -> list[dict[str, Any]]:
        """Score a complete phrase after a pause, before changing the menu step."""
        if not self.language or incoming.size == 0:
            return []
        self.pending_pcm = np.concatenate((self.pending_pcm, incoming))
        events: list[dict[str, Any]] = []

        while self.pending_pcm.size >= CHUNK_SAMPLES:
            chunk = self.pending_pcm[:CHUNK_SAMPLES]
            self.pending_pcm = self.pending_pcm[CHUNK_SAMPLES:]
            chunk_vad, speech_frames = self._score_silero_chunk(chunk)
            if chunk_vad >= SILERO_SPEECH_THRESHOLD:
                self.active_chunks += 1
                self.quiet_chunks = 0
                self.segment_speech_frames += speech_frames
                self.segment_peak_vad = max(self.segment_peak_vad, chunk_vad)
            elif self.active_chunks:
                self.quiet_chunks += 1
            else:
                self.segment_pcm = chunk[-CHUNK_SAMPLES * PRE_ROLL_CHUNKS:]
                continue

            level = float(np.sqrt(np.mean(chunk ** 2)))
            self.segment_peak_rms = max(self.segment_peak_rms, level)
            if level < self.segment_peak_rms * BACKGROUND_RMS_RATIO:
                self.background_tail += 1
            else:
                self.background_tail = 0

            self.segment_pcm = np.concatenate((self.segment_pcm, chunk))
            if self.segment_pcm.size > MAX_WINDOW_SAMPLES:
                self.segment_too_long = True
                self.segment_pcm = self.segment_pcm[-MAX_WINDOW_SAMPLES:]
            vad_ended = self.quiet_chunks >= CUT_SILENCE_CHUNKS
            returned_to_background = not vad_ended and self.background_tail >= BACKGROUND_TAIL_CHUNKS
            if not vad_ended and not returned_to_background:
                continue

            if self.segment_speech_frames < SILERO_MIN_SPEECH_FRAMES or self.segment_peak_vad < SILERO_MIN_PEAK_PROB:
                self.clear_audio_state()
                continue

            # Keep one quiet chunk for word endings. Background speech can need more context.
            trailing_chunks = self.background_tail - 2 if returned_to_background else CUT_SILENCE_CHUNKS - 1
            eval_audio = self.segment_pcm[: -CHUNK_SAMPLES * trailing_chunks]
            if returned_to_background:
                eval_audio = self._foreground_audio(eval_audio)
            elif self.segment_too_long:
                eval_audio = None
            if eval_audio is None:
                events.append({"type": "voice_unmatched", "step": self.active_step})
                self.clear_audio_state()
                continue

            options = available_options(self.active_step, self.order["drink"]) if self.active_step else ()
            can_go_back = self.previous_step() is not None
            # Saturated samples can sound like a different word. In particular, a
            # shouted choice must not become a Back command that rolls the order back.
            clipped = np.mean(np.abs(eval_audio) >= .995) > .02
            decision = self.engine.decide(
                self.active_step, self.language, options, eval_audio, check_back=can_go_back and not clipped
            )
            if decision is None and self.active_step:
                tail = self.segment_pcm[-CHUNK_SAMPLES * trailing_chunks:]
                tail_level = float(np.sqrt(np.mean(tail ** 2)))
                if returned_to_background or clipped or tail_level > self.segment_peak_rms * RETRY_NOISE_FLOOR_RATIO:
                    retry_audio = filter_noisy_phrase(eval_audio)
                    decision = self.engine.decide(
                        self.active_step, self.language, options, retry_audio, check_back=False
                    )
            if decision == BACK_OPTION_ID and can_go_back and not clipped:
                events.append(self.go_back())
                continue
            if decision == NEW_CUP_OPTION_ID and self.active_step is None and not clipped:
                self.reset_order()
                events.append(self.snapshot(event="reset"))
                continue
            if self.active_step and any(opt["id"] == decision for opt in options):
                events.append(self._lock_choice(self.active_step, decision))
                continue
            events.append({"type": "voice_unmatched", "step": self.active_step})
            self.clear_audio_state()

        return events


app = FastAPI(title="Local Jev Cafe")
engine = JevEngine()

STATIC_DIR = Path(__file__).parent / "static"
STATIC_DIR.mkdir(exist_ok=True)
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.on_event("startup")
def on_startup() -> None:
    engine.load_model()


@app.get("/")
def index() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")


@app.api_route("/demo/local-jev-cafe.mp4", methods=["GET", "HEAD"], include_in_schema=False)
def demo_film() -> FileResponse:
    return FileResponse(STATIC_DIR.parent / "demo" / "local-jev-cafe.mp4", media_type="video/mp4")


@app.api_route("/demo/local-jev-cafe-ja.mp4", methods=["GET", "HEAD"], include_in_schema=False)
def japanese_demo_film() -> FileResponse:
    return FileResponse(STATIC_DIR.parent / "demo" / "local-jev-cafe-ja.mp4", media_type="video/mp4")


@app.get("/api/menu")
def get_menu() -> dict[str, Any]:
    return public_menu()

@app.websocket("/ws")
async def websocket_endpoint(ws: WebSocket) -> None:
    await ws.accept()
    session = await engine.run(CoffeeOrderSession, engine, ws.query_params.get("lang"))
    await ws.send_json(session.snapshot(event="connected"))

    try:
        while True:
            msg = await ws.receive()
            if msg["type"] == "websocket.disconnect":
                break

            if msg.get("bytes") is not None:
                raw_bytes = msg["bytes"]
                if len(raw_bytes) > CHUNK_SAMPLES * 4 or len(raw_bytes) % 4:
                    continue
                pcm = np.frombuffer(raw_bytes, dtype="<f4")
                if not np.isfinite(pcm).all():
                    continue
                events = await engine.run(session.process_pcm, pcm)
                for ev in events:
                    await ws.send_json(ev)
            elif msg.get("text") is not None:
                try:
                    data = json.loads(msg["text"])
                except ValueError:
                    continue
                if not isinstance(data, dict):
                    continue
                action = data.get("type")
                if action == "reset":
                    await engine.run(session.reset_order)
                    await ws.send_json(session.snapshot(event="reset"))
                elif action == "language" and isinstance(data.get("lang"), str):
                    await engine.run(session.set_language, data["lang"])
                    await ws.send_json(session.snapshot(event="language_changed"))
                elif action == "reset_audio":
                    await engine.run(session.clear_audio_state, True)
                elif action == "set_step":
                    await engine.run(session.set_step, data.get("step"))
                    await ws.send_json(session.snapshot(event="step_changed"))
                elif action == "select":
                    ev = await engine.run(session.select_manual, data.get("step", ""), data.get("value", ""))
                    await ws.send_json(ev)
                elif action == "undo" and type(data.get("id")) is int:
                    event = await engine.run(session.undo_choice, data["id"])
                    await ws.send_json(event)
                elif action == "back":
                    ev = await engine.run(session.go_back, True)
                    await ws.send_json(ev)
    except WebSocketDisconnect:
        pass
