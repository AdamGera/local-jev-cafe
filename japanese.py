"""Recognize a Japanese request for one menu choice or café command."""

import re
from unicodedata import category, normalize

from menu import BACK_OPTION_ID, NEW_CUP_OPTION_ID, STEPS, VOICE_COMMANDS, available_options


JAPANESE_COMMANDS = VOICE_COMMANDS["ja"]


def normalize_japanese(text):
    # Keep kana, kanji and numbers. Match hiragana and katakana spellings alike.
    clean = (char for char in normalize("NFKC", text) if category(char)[0] in "LMN")
    return "".join(chr(ord(char) + 0x60) if "ぁ" <= char <= "ゖ" else char for char in clean)


def choice_aliases(text):
    return "|".join(re.escape(normalize_japanese(alias)) for alias in text.split("、"))


REQUEST_PREFIX = rf"(?:{choice_aliases('えっと、あの、じゃあ')})?"
REQUEST_ENDINGS = (
    "ください、してください、お願いします、お願いいたします、お願い、です、します"
    "、がいい、がいいです、一つ、一つください、一つお願いします"
)
REQUEST_END = rf"ノ?[ヲニデ]?(?:{choice_aliases(REQUEST_ENDINGS)})?"


def matches_request(utterance, choice):
    return re.fullmatch(rf"{REQUEST_PREFIX}(?:{choice}){REQUEST_END}", utterance) is not None


def japanese_prompt(step_id):
    context = ["喫茶店での日本語の注文。"]
    if step_id:
        words = "。".join(option["label"]["ja"] for option in STEPS[step_id]["options"])
        context.append(words + "。")
    if step_id == "milk":
        context.append("ラクトースフリー。ソイミルク。")
    context.append("戻ってください。もう一杯作る。")
    return "".join(context)


def match_japanese_request(text, step_id, options, check_back):
    """Return the ID and spoken aliases to confirm, after checking the current recipe."""
    utterance = normalize_japanese(text)
    back = JAPANESE_COMMANDS["back"][1]
    another = JAPANESE_COMMANDS["new_cup"][1]
    if check_back and matches_request(utterance, choice_aliases(back)):
        return BACK_OPTION_ID, back
    if step_id is None:
        return (NEW_CUP_OPTION_ID, another) if matches_request(utterance, choice_aliases(another)) else None

    temperatures = STEPS["temp"]["options"]
    for option in options:
        aliases = option["voice"]["ja"]
        drink_or_ingredient = choice_aliases(aliases)
        if matches_request(utterance, drink_or_ingredient):
            return option["id"], aliases
        if step_id != "drink":
            continue
        # Understand an attached temperature without advancing a second stage.
        # If the recipe can't be served that way, keep the current order.
        recipe_temperatures = {temp["id"] for temp in available_options("temp", option["id"])}
        for temperature in temperatures:
            if temperature["id"] not in recipe_temperatures:
                continue
            temp = choice_aliases(temperature["voice"]["ja"])
            drink = drink_or_ingredient
            phrase = rf"(?:(?:{temp})(?:ノ)?(?:{drink})|(?:{drink})(?:ヲ)?(?:{temp}))"
            if matches_request(utterance, phrase):
                return option["id"], aliases
    return None
