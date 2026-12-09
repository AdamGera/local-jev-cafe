from pathlib import Path
import unittest
from unittest.mock import patch

import numpy as np

from japanese import match_japanese_request
from menu import (
    BACK_OPTION_ID, LOCALES, NEW_CUP_OPTION_ID, RECIPES, STEPS, VOICE_COMMANDS, available_options,
    new_cup_confirmation, voice_question,
)
from server import CHUNK_SAMPLES, CoffeeOrderSession, JevEngine

ILLUSTRATIONS = Path(__file__).resolve().parents[1] / "static" / "illustrations"


class MenuTests(unittest.TestCase):
    def test_every_recipe_uses_valid_and_illustrated_choices(self):
        coffee_ids = {option["id"] for option in STEPS["drink"]["options"]}
        self.assertEqual(set(RECIPES), coffee_ids)
        milk_ids = {option["id"] for option in STEPS["milk"]["options"]}
        for option in STEPS["milk"]["options"]:
            self.assertEqual(set(option["label"]), set(LOCALES))
            if option["image"]:
                self.assertTrue((ILLUSTRATIONS / f'{option["image"]}.png').is_file())
        for coffee, recipe in RECIPES.items():
            with self.subTest(coffee=coffee):
                temperatures = {option["id"] for option in available_options("temp", coffee)}
                self.assertEqual(temperatures, {"Hot"} if coffee == "Flat white" else {"Hot", "Iced"})
                self.assertEqual(set(recipe["photos"]), temperatures)
                has_splash = coffee in {"Americano", "Espresso"}
                self.assertEqual(recipe["milk"], "splash" if has_splash else "required")
                milks = {option["id"] for option in available_options("milk", coffee)}
                self.assertEqual(milks, milk_ids if has_splash else milk_ids - {"No milk"})
                if has_splash:
                    self.assertEqual(set(recipe["withMilk"]), temperatures)
                    self.assertNotEqual(recipe["photos"], recipe["withMilk"])
                for image in (*recipe["photos"].values(), *recipe.get("withMilk", {}).values()):
                    self.assertTrue((ILLUSTRATIONS / f"{image}.png").is_file())

    def test_all_available_combinations_form_a_complete_order(self):
        for language in LOCALES:
            for coffee, recipe in RECIPES.items():
                for temp in recipe["photos"]:
                    for milk in available_options("milk", coffee):
                        with self.subTest(language=language, coffee=coffee, temp=temp, milk=milk["id"]):
                            session = CoffeeOrderSession(None, language)
                            session.select_manual("drink", coffee)
                            if session.active_step == "temp":
                                session.select_manual("temp", temp)
                            completed = session.select_manual("milk", milk["id"])
                            self.assertTrue(completed["complete"])
                            self.assertEqual(completed["order"], {"drink": coffee, "temp": temp, "milk": milk["id"]})

    def test_choice_labels_map_back_to_the_same_menu_ids_in_all_languages(self):
        for language in LOCALES:
            for step in STEPS:
                options = available_options(step, "Americano")
                question, mapping = voice_question(step, language, options)
                self.assertEqual(len(mapping), len(options) + 1)
                self.assertEqual(set(question["criteria"]), set(mapping))
                self.assertEqual(set(mapping.values()) - {"__none__"}, {o["id"] for o in options})

    def test_hot_only_recipe_skips_temperature_and_preserves_milk_on_undo(self):
        session = CoffeeOrderSession(None, "en")
        session.select_manual("drink", "Americano")
        session.select_manual("temp", "Iced")
        session.select_manual("milk", "No milk")
        session.set_step("drink")
        result = session.select_manual("drink", "Flat white")
        self.assertEqual(result["active_step"], "milk")
        self.assertEqual(result["order"], {"drink": "Flat white", "temp": "Hot", "milk": None})
        session.select_manual("milk", "No milk")
        self.assertEqual(session.active_step, "milk")
        restored = session.undo_choice(result["undo"]["id"])
        self.assertEqual(restored["order"], {"drink": "Americano", "temp": "Iced", "milk": "No milk"})

    def test_editing_temperature_keeps_the_chosen_milk(self):
        session = CoffeeOrderSession(None, "ar")
        session.select_manual("drink", "Latte")
        session.select_manual("temp", "Hot")
        session.select_manual("milk", "Soy milk")
        session.set_step("temp")
        adjusted = session.select_manual("temp", "Iced")
        self.assertTrue(adjusted["complete"])
        self.assertEqual(adjusted["order"], {"drink": "Latte", "temp": "Iced", "milk": "Soy milk"})


class VoiceTests(unittest.TestCase):
    def test_english_and_arabic_need_confirmation_to_start_another_cup(self):
        class Session(CoffeeOrderSession):
            def _score_silero_chunk(self, chunk):
                return (1.0, 5) if chunk.any() else (0.0, 0)

        phrase = np.concatenate((np.full(4 * CHUNK_SAMPLES, .4), np.zeros(3 * CHUNK_SAMPLES))).astype(np.float32)
        engine = JevEngine()
        for language in ("en", "ar"):
            with self.subTest(language=language):
                session = Session(engine, language)
                session.select_manual("drink", "Latte")
                session.select_manual("temp", "Hot")
                finished = session.select_manual("milk", "Oat milk")
                new_cup = VOICE_COMMANDS[language]["new_cup"][0]
                back = VOICE_COMMANDS[language]["back"][0]
                _, confirm = new_cup_confirmation(language)

                scores = {
                    "completion": {new_cup: .92, back: .08},
                    "command": {back: .03},
                    "confirm_cup": {confirm: .15},
                }
                engine._scores = lambda *_: scores
                self.assertEqual(session.process_pcm(phrase), [{"type": "voice_unmatched", "step": None}])
                self.assertEqual(session.order, finished["order"])

                scores["confirm_cup"][confirm] = .95
                reset, = session.process_pcm(phrase)
                self.assertEqual(reset["event"], "reset")
                self.assertEqual(reset["active_step"], "drink")
                self.assertEqual(reset["language"], language)
                self.assertIsNone(reset["undo"])
                self.assertTrue(all(value is None for value in reset["order"].values()))

                with patch.object(engine, "decide", return_value=NEW_CUP_OPTION_ID):
                    self.assertEqual(session.process_pcm(phrase), [{"type": "voice_unmatched", "step": "drink"}])
                    self.assertEqual(session.order, reset["order"])

    def test_japanese_matches_every_catalog_label_and_respects_recipe_limits(self):
        for step, catalog in STEPS.items():
            options = available_options(step, "Americano")
            for choice in catalog["options"]:
                with self.subTest(step=step, label=choice["label"]["ja"]):
                    phrase = choice["label"]["ja"] + "で、お願いします。"
                    candidate, _ = match_japanese_request(phrase, step, options, True)
                    self.assertEqual(candidate, choice["id"])

        cases = [
            ("drink", None, "アイスのラテを一つ", "Latte"),
            ("drink", None, "アイスのフラットホワイト", None),
            ("drink", None, "ラテかモカ", None),
            ("temp", "Flat white", "アイス", None),
            ("temp", "Latte", "アイスはいりません", None),
            ("milk", "Americano", "ブラックで", "No milk"),
            ("milk", "Latte", "ミルクなしで", None),
            ("milk", "Latte", "豆乳は入れないで", None),
            ("milk", "Latte", "ｿｲﾐﾙｸで", "Soy milk"),
            ("milk", "Latte", "前に戻って", BACK_OPTION_ID),
            ("milk", "Latte", "もう一杯作って", None),
            (None, "Latte", "もう一杯お願いします", NEW_CUP_OPTION_ID),
            (None, "Latte", "もう一杯はいりません", None),
        ]
        for step, drink, phrase, expected in cases:
            with self.subTest(phrase=phrase):
                options = available_options(step, drink) if step else []
                match = match_japanese_request(phrase, step, options, True)
                self.assertEqual(match[0] if match else None, expected)

    def test_japanese_requires_jev_to_confirm_and_rejects_unmatched_speech(self):
        engine = JevEngine()
        window = np.zeros(CHUNK_SAMPLES, dtype=np.float32)
        options = available_options("milk", "Latte")
        with (
            patch.object(engine, "transcribe_japanese", return_value="明日は雨です。") as transcript,
            patch.object(engine, "_scores", return_value={"verify": {"Yes": .30}, "words": {"Match": .50}}) as scores,
        ):
            self.assertIsNone(engine.decide("milk", "ja", options, window))
            scores.assert_not_called()
            transcript.return_value = "オーツミルクをお願いします。"
            self.assertIsNone(engine.decide("milk", "ja", options, window))
            scores.return_value = {"verify": {"Yes": .94}, "words": {"Match": .88}}
            self.assertEqual(engine.decide("milk", "ja", options, window), "Oat milk")
            transcript.return_value = "前に戻って。"
            self.assertIsNone(engine.decide("milk", "ja", options, window, check_back=False))
            self.assertEqual(engine.decide("milk", "ja", options, window, check_back=True), BACK_OPTION_ID)
            transcript.return_value = "もう一杯作る。"
            self.assertEqual(engine.decide(None, "ja", (), window), NEW_CUP_OPTION_ID)

    def test_a_foreground_phrase_ends_even_when_background_speech_continues(self):
        class Session(CoffeeOrderSession):
            def _score_silero_chunk(self, chunk):
                return .9, 5

        engine = JevEngine()
        session = Session(engine, "en")
        background = np.full(CHUNK_SAMPLES, .02, dtype=np.float32)
        phrase = np.full(CHUNK_SAMPLES, .2, dtype=np.float32)
        with patch.object(engine, "decide", return_value="Latte") as decide:
            for chunk in [background] * 30 + [phrase] * 4 + [background] * 4:
                self.assertEqual(session.process_pcm(chunk), [])
            decide.assert_not_called()
            selected, = session.process_pcm(background)
            self.assertEqual(selected["selection"], {"step": "drink", "value": "Latte"})
            audio = decide.call_args.args[3]
            self.assertEqual(audio.size, 8 * CHUNK_SAMPLES)
            np.testing.assert_array_equal(audio[2 * CHUNK_SAMPLES:6 * CHUNK_SAMPLES], np.tile(phrase, 4))

    def test_clipped_audio_cannot_undo_the_current_order(self):
        class Session(CoffeeOrderSession):
            def _score_silero_chunk(self, chunk):
                return (.9, 5) if chunk.any() else (0., 0)

        engine = JevEngine()
        session = Session(engine, "ar")
        session.select_manual("drink", "Latte")
        overloaded = np.tile(np.array([1., -1.], dtype=np.float32), 2 * CHUNK_SAMPLES)
        pause = np.zeros(3 * CHUNK_SAMPLES, dtype=np.float32)
        with patch.object(engine, "decide", return_value=BACK_OPTION_ID) as decide:
            unmatched, = session.process_pcm(np.concatenate((overloaded, pause)))
            self.assertEqual(unmatched, {"type": "voice_unmatched", "step": "temp"})
            self.assertEqual(session.order["drink"], "Latte")
            self.assertFalse(decide.call_args.kwargs["check_back"])

    def test_waits_for_complete_phrase_before_moving_to_the_next_step(self):
        class Recognizer:
            calls = []

            def decide(self, step, language, options, audio, check_back=False):
                self.calls.append((step, language, audio.size))
                return "Espresso"

        class Session(CoffeeOrderSession):
            def _score_silero_chunk(self, chunk):
                return (1.0, 5) if chunk.any() else (0.0, 0)

        engine = Recognizer()
        session = Session(engine, "en")
        speech = np.ones(CHUNK_SAMPLES, dtype=np.float32)
        pause = np.zeros(CHUNK_SAMPLES, dtype=np.float32)
        for chunk in (speech, speech, speech, speech, pause, pause, speech, pause, pause):
            self.assertEqual(session.process_pcm(chunk), [])
        self.assertEqual(engine.calls, [])
        selected = session.process_pcm(pause)
        self.assertEqual([event["selection"] for event in selected], [{"step": "drink", "value": "Espresso"}])
        self.assertEqual([call[0] for call in engine.calls], ["drink"])
        self.assertEqual(session.active_step, "temp")
        self.assertIsNone(session.order["temp"])

    def test_audio_cannot_choose_no_milk_when_it_is_not_available(self):
        engine = JevEngine()
        engine._scores = lambda *_: {"route": {"Black": .95, "Other": .05}, "black": {"Black": .99}}
        self.assertIsNone(engine.decide("milk", "en", available_options("milk", "Cappuccino"), None))
        self.assertEqual(engine.decide("milk", "en", available_options("milk", "Americano"), None), "No milk")

    def test_spoken_iced_flat_white_does_not_become_a_hot_order(self):
        engine = JevEngine()

        def scores(questions, audio):
            if "verify" in questions:
                return {"verify": {"Yes": .94, "No": .03, "Else": .03}}
            if "check" in questions:
                iced = {"Iced": .90, "Hot": .05, "Other": .05}
                return {"choice": iced, "check": iced}
            return {
                "choice": {"Flat white": .95, "Unrelated": .05},
                "intent": {"Order": .96, "Declined": .02, "Undecided": .02},
            }

        engine._scores = scores
        self.assertIsNone(engine.decide("drink", "en", available_options("drink", None), None))


if __name__ == "__main__":
    unittest.main()
