from typing import Any

LOCALES = {"en": ("English", "ltr"), "ar": ("العربية", "rtl"), "ja": ("日本語", "ltr")}
STEP_ORDER = ("drink", "temp", "milk")


def option(value, en, ar, ja, *, image=None, voice_en=None, voice_ar=None, voice_ja=None):
    return {
        "id": value,
        "label": {"en": en, "ar": ar, "ja": ja},
        "image": image,
        "voice": {"en": voice_en or en, "ar": voice_ar or ar, "ja": voice_ja or ja},
    }


STEPS = {
    "drink": {
        "title": {"en": "Coffee", "ar": "القهوة", "ja": "コーヒー"},
        "prompt": {"en": "Choose your coffee", "ar": "اختر قهوتك", "ja": "コーヒーを選ぶ"},
        "question": {
            "en": "Which coffee did the speaker ask for in English in audio_0?",
            "ar": "ما اسم القهوة التي طلبها المتحدث بالعربية في audio_0؟",
            "ja": "audio_0で話者が注文したコーヒーはどれですか？",
        },
        "options": [
            option("Cappuccino", "Cappuccino", "كابتشينو", "カプチーノ"),
            option("Americano", "Americano", "أمريكانو", "アメリカーノ", voice_ja="アメリカーノ、カフェアメリカーノ"),
            option("Latte", "Latte", "لاتيه", "カフェラテ", voice_ja="カフェラテ、ラテ"),
            option("Espresso", "Espresso", "إسبريسو", "エスプレッソ"),
            option("Flat white", "Flat white", "فلات وايت", "フラットホワイト"),
            option("Mocha", "Mocha", "موكا", "カフェモカ", voice_ja="カフェモカ、モカ"),
        ],
    },
    "temp": {
        "title": {"en": "Temperature", "ar": "الحرارة", "ja": "温度"},
        "prompt": {"en": "Hot or iced?", "ar": "ساخنة أم مثلجة؟", "ja": "ホットとアイス、どちらにしますか？"},
        "question": {
            "en": "Which serving temperature did the speaker ask for in English in audio_0?",
            "ar": "هل طلب المتحدث القهوة ساخنة أم باردة في audio_0؟",
            "ja": "audio_0でコーヒーはホットとアイスのどちらで注文しましたか？",
        },
        "options": [
            option("Hot", "Hot", "ساخنة", "ホット", voice_ja="ホット、温かい、暖かい、あたたかい", voice_en="Hot or warm coffee", voice_ar="قال ساخن أو ساخنة أو حار أو حارة"),
            option("Iced", "Iced", "مثلجة", "アイス", voice_ja="アイス、冷たい、冷やした、氷入り", voice_en="Iced or cold coffee", voice_ar="قال مثلج أو مثلجة أو بارد أو باردة أو مع الثلج"),
        ],
    },
    "milk": {
        "title": {"en": "Milk", "ar": "الحليب", "ja": "ミルク"},
        "prompt": {"en": "Choose your milk", "ar": "اختر نوع الحليب", "ja": "ミルクを選ぶ"},
        "question": {
            "en": "Which milk option did the speaker explicitly request in English in audio_0?",
            "ar": "ما خيار الحليب الذي طلبه المتحدث بوضوح بالعربية في audio_0؟",
            "ja": "audio_0で話者が指定したミルクはどれですか？",
        },
        "options": [
            option("No milk", "No milk", "بدون حليب", "ミルクなし", voice_ja="ミルクなし、牛乳なし、ブラック", voice_en="No milk, black, or plain",
                   voice_ar="بدون حليب، بلا حليب، أو قهوة سادة"),
            option("Whole milk", "Whole milk", "حليب كامل الدسم", "普通の牛乳", voice_ja="普通の牛乳、牛乳、全乳、成分無調整牛乳", image="milk-whole",
                   voice_en="Whole milk, regular milk, or full-fat milk",
                   voice_ar="حليب كامل الدسم، حليب عادي"),
            option("Skim milk", "Skim milk", "حليب خالي الدسم", "無脂肪乳", voice_ja="無脂肪乳、無脂肪の牛乳、スキムミルク", image="milk-skim",
                   voice_en="Skim, fat-free, or nonfat dairy milk", voice_ar="حليب خالي الدسم أو منزوع الدسم"),
            option("Lactose-free milk", "Lactose-free milk", "حليب خالٍ من اللاكتوز", "乳糖不使用の牛乳", voice_ja="乳糖不使用の牛乳、乳糖ゼロ、乳糖ゼロの牛乳、ラクトースフリー、乳糖なし", image="milk-lactose-free",
                   voice_en="Lactose-free dairy milk or lactose-free", voice_ar="حليب خالٍ من اللاكتوز أو بدون لاكتوز"),
            option("Oat milk", "Oat milk", "حليب الشوفان", "オーツミルク", voice_ja="オーツミルク、オートミルク、オーツ麦", image="milk-oat",
                   voice_en="Oat milk or oats", voice_ar="حليب الشوفان أو شوفان"),
            option("Soy milk", "Soy milk", "حليب الصويا", "豆乳", voice_ja="豆乳、ソイミルク、ソイ", image="milk-soy",
                   voice_en="Soy milk, soya milk, or soy", voice_ar="حليب الصويا أو صويا"),
            option("Almond milk", "Almond milk", "حليب اللوز", "アーモンドミルク", voice_ja="アーモンドミルク、アーモンド", image="milk-almond",
                   voice_en="Almond milk or almond", voice_ar="حليب اللوز أو لوز"),
            option("Coconut milk", "Coconut milk", "حليب جوز الهند", "ココナッツミルク", voice_ja="ココナッツミルク、ココナツミルク", image="milk-coconut",
                   voice_en="Coconut milk or coconut", voice_ar="حليب جوز الهند أو جوز الهند"),
        ],
    },
}

# Milk is either part of the recipe or an optional splash. Each recipe lists the
# serving temperatures that the bar offers and the corresponding drink photos.
RECIPES = {
    "Cappuccino": {"milk": "required", "photos": {"Hot": "cappuccino-hot", "Iced": "cappuccino-iced"}},
    "Americano": {
        "milk": "splash",
        "photos": {"Hot": "americano-hot", "Iced": "americano-iced"},
        "withMilk": {"Hot": "americano-milk-hot", "Iced": "americano-milk-iced"},
    },
    "Latte": {"milk": "required", "photos": {"Hot": "latte-hot", "Iced": "latte-iced"}},
    "Espresso": {
        "milk": "splash",
        "photos": {"Hot": "espresso-hot", "Iced": "espresso-iced"},
        "withMilk": {"Hot": "espresso-milk-hot", "Iced": "espresso-milk-iced"},
    },
    "Flat white": {"milk": "required", "photos": {"Hot": "flat-white-hot"}},
    "Mocha": {"milk": "required", "photos": {"Hot": "mocha-hot", "Iced": "mocha-iced"}},
}

BACK_OPTION_ID = "__back__"
NEW_CUP_OPTION_ID = "__new_cup__"
NONE_OPTION_ID = "__none__"
VOICE_COMMANDS = {
    "en": {
        "back": ("Go back", "The speaker explicitly says undo, go back, back, or previous step"),
        "new_cup": ("Build another cup", "Asks to start a new order, build another cup, have another coffee, or start over."),
        "other": ("Unrelated", "Silence, noise, or speech that does not request an available option"),
    },
    "ar": {
        "back": ("ارجع", "المتحدث يقول بوضوح تراجع أو ارجع أو رجوع أو الخطوة السابقة"),
        "new_cup": ("حضّر كوبًا آخر", "يطلب بوضوح تحضير كوب آخر أو فنجان آخر، أو بدء طلب جديد، أو البدء من جديد."),
        "other": ("غير متعلق", "صمت أو ضوضاء أو كلام لا يطلب أحد الخيارات المتاحة"),
    },
    "ja": {
        "back": ("戻る", "戻る、戻って、前に戻る、前に戻って、前の画面に戻る、前の画面に戻って、やり直す"),
        "new_cup": ("もう一杯作る", "もう一杯作る、もう一杯作って、もう一杯、もう1杯、新しい注文、別のコーヒーを作りたい"),
        "other": ("その他", "別の話題、飲み物や材料の拒否、選んでいない、無音や雑音"),
    },
}


def available_options(step_id: str, drink: str | None) -> list[dict[str, Any]]:
    options = STEPS[step_id]["options"]
    if step_id == "drink":
        return options
    recipe = RECIPES.get(drink)
    if recipe is None:
        return []
    if step_id == "temp":
        return [opt for opt in options if opt["id"] in recipe["photos"]]
    return [opt for opt in options if opt["id"] != "No milk" or recipe["milk"] == "splash"]


def choice_question(instructions, criteria):
    return {"type": "choice", "instructions": instructions, "criteria": dict(criteria)}


def voice_question(step_id: str, lang: str, options):
    keys = {"Hot": "ساخن", "Iced": "بارد"} if lang == "ar" and step_id == "temp" else {}
    entries = [(opt["id"], keys.get(opt["id"], opt["label"][lang]), opt["voice"][lang]) for opt in options]
    entries.append((NONE_OPTION_ID, *VOICE_COMMANDS[lang]["other"]))
    question = choice_question(STEPS[step_id]["question"][lang], [(key, text) for _, key, text in entries])
    return question, {key: value for value, key, _ in entries}


def back_question(lang):
    back = VOICE_COMMANDS[lang]["back"]
    if lang == "en":
        return choice_question("Which type of phrase did you hear in audio_0?", [
            (back[0], back[1]),
            ("A drink or ingredient name", "Ordering or naming a coffee, milk type, or serving temperature."),
            ("Other", "Any other speech, noise, or music."),
        ])
    return choice_question("ما نوع العبارة التي سمعتها في audio_0؟", [
        (back[0], back[1]),
        ("اسم قهوة أو مكوّن", "يذكر اسم القهوة أو الحليب أو طريقة تقديمها، مثل الشوفان أو الصويا أو الساخنة أو الباردة."),
        ("غير متعلق", "كلام آخر أو صمت أو ضوضاء."),
    ])


def completion_question(lang):
    commands = VOICE_COMMANDS[lang]
    entries = [(NEW_CUP_OPTION_ID, *commands["new_cup"]), (BACK_OPTION_ID, *commands["back"])]
    if lang == "en":
        prompt = "What does the speaker explicitly request in audio_0 after finishing a café order?"
        rejected = ("Keep this order", "Declines another cup, asks to keep the current order, or says do not start over.")
        other = ("Other", "An acknowledgement, a coffee or ingredient name on its own, or unrelated speech or noise.")
    else:
        prompt = "ماذا يطلب المتحدث صراحةً في audio_0 عند اكتمال طلب القهوة؟"
        rejected = ("الإبقاء على الطلب", "يرفض كوبًا آخر أو يريد إبقاء الطلب الحالي أو يقول لا تبدأ من جديد.")
        other = ("كلام آخر", "شكر أو موافقة عامة أو مجرد اسم قهوة أو مكوّن أو كلام غير متعلق أو ضوضاء.")
    criteria = [(label, description) for _, label, description in entries] + [rejected, other]
    return choice_question(prompt, criteria), {label: value for value, label, _ in entries}


def new_cup_confirmation(lang):
    if lang == "en":
        return choice_question("Which sentence is closest to what the speaker actually says in audio_0?", {
            "Another": "Build another cup, start a new order, or I want another coffee.",
            "Refusal": "Don't build another cup, I don't want another coffee, no thanks, or don't start over.",
            "Already": "I built another cup, I already ordered, or any statement about a previous coffee.",
            "Different": "None of these words or requests.",
        }), "Another"
    return choice_question("أي نص يطابق الكلام في audio_0؟ انتبه إلى الكلمات الأولى، خصوصًا لا ولقد.", {
        "حضّر كوبًا آخر": "يقول حضّر كوبًا آخر، أريد كوبًا آخر، أريد قهوة أخرى، ابدأ طلبًا جديدًا، أو خلينا نبدأ من جديد.",
        "لا تحضّر كوبًا آخر": "يقول لا تحضّر كوبًا آخر، لا أريد كوبًا آخر، أو لا تبدأ طلبًا جديدًا.",
        "لقد حضّرت كوبًا آخر": "يقول لقد حضّرت كوبًا آخر، أو حضّرتُ كوبًا آخر بالفعل.",
        "شيء آخر": "يقول كلمات مختلفة مثل شكرًا أو ارجع.",
    }), "حضّر كوبًا آخر"


def temperature_questions(lang):
    aliases = {opt["id"]: opt["voice"][lang] for opt in STEPS["temp"]["options"]}
    if lang == "en":
        primary = choice_question("Did the speaker ask for a hot drink or an iced drink in audio_0?", {
            "Hot": aliases["Hot"], "Iced": aliases["Iced"],
            "Other": "No clear temperature request, a refusal, or another request.",
        })
        check = choice_question("Which temperature does the speaker actually want in audio_0?", {
            "Hot": "Hot or warm. Explicitly asks for a hot drink.",
            "Iced": "Iced, cold, or with ice. Explicitly asks for a cold drink.",
            "Refusal": "Not hot, not iced, or rejecting a temperature without picking the other.",
            "Unrelated": "Names neither temperature, or asks for room temperature or something else.",
        })
        return {"choice": primary, "check": check}, {"Hot": "Hot", "Iced": "Iced"}
    question = "ما الذي قاله المتحدث في audio_0: ساخنة أم باردة مع الثلج؟"
    primary = choice_question(question, {
        "ساخن": aliases["Hot"], "بارد": aliases["Iced"],
        "لا اختيار": "لا يطلب خيارًا واحدًا بوضوح، أو يرفض خيارًا، أو يتكلم عن شيء آخر.",
    })
    check = choice_question(question, {
        "ساخن": aliases["Hot"], "بارد": aliases["Iced"],
        "رفض": "يرفض أن تكون ساخنة أو باردة دون أن يختار طريقة تقديم",
        "آخر": "كلام عن شيء آخر لا يطلب حرارة القهوة",
    })
    return {"choice": primary, "check": check}, {"ساخن": "Hot", "بارد": "Iced"}


def english_request_question(topic):
    return choice_question(f"Which description best matches what the speaker actually says in audio_0 about the {topic}?", {
        "Order": "Says a single coffee choice by name, or orders one coffee",
        "Declined": "Rejects or rules out a named choice by saying no, not, or do not want",
        "Undecided": "Says several menu choices, with or, without deciding",
        "Different": "Talks about another topic or names a different item",
    })


def verify_choice_question(label, lang):
    if lang == "en":
        return choice_question(f"How does the speaker talk about {label} in audio_0?", {
            "Yes": f"The speaker names or chooses {label}.",
            "No": f"The speaker explicitly says no or not before {label}, or does not want it.",
            "Else": "Different speech or asks about a choice without deciding.",
        })
    return choice_question(f"ماذا يقول المتحدث عن {label} في audio_0؟", {
        "طلب": f"يذكر {label} بوصفه الخيار الذي يريده.",
        "رفض": f"يقول لا أريد {label} أو يرفضه صراحة.",
        "آخر": "يتكلم عن شيء آخر أو دون اختيار.",
    })


EN_PLANT_MILK = {
    "Oat milk": ("Oat", "Oat milk or oat"),
    "Soy milk": ("Soy", "Soy milk, soya milk, or soy"),
    "Almond milk": ("Almond", "Almond milk or almond"),
    "Coconut milk": ("Coconut", "Coconut milk or coconut"),
}
EN_DAIRY_MILK = {
    "Whole milk": ("Whole", "Whole milk, full-fat milk, or regular milk"),
    "Skim milk": ("Skim", "Skim milk or nonfat milk"),
    "Lactose-free milk": ("Lactose-free", "Lactose-free dairy milk"),
}
EN_MILK_IDS = {key: option_id for option_id, (key, _) in {**EN_PLANT_MILK, **EN_DAIRY_MILK}.items()}


def english_milk_questions():
    plant = dict(EN_PLANT_MILK.values())
    dairy = dict(EN_DAIRY_MILK.values())
    return {
        "route": choice_question("Which kind of milk does the speaker say in audio_0?", {
            "Plant": "Oat milk, soy or soya milk, almond milk, or coconut milk.",
            "Dairy": "Whole milk, regular milk, skim milk, nonfat milk, or lactose-free dairy milk.",
            "Black": "No milk, black, or without milk.",
            "Other": "The speaker does not clearly request one milk option or talks about another item.",
        }),
        "plant": choice_question("Which plant ingredient is spoken in audio_0: oat, soy, almond, or coconut?", {
            **plant, "Other": "Does not say oat, soy, almond, or coconut.",
        }),
        "dairy": choice_question("Which kind of dairy milk is explicitly requested in audio_0?", {
            **dairy, "Other": "No dairy milk is requested, including plant milk or a different request.",
        }),
        "ingredient": choice_question("What is the word before milk in audio_0?", {
            **plant, **dairy, "None": "No milk or black",
            "Other": "Names another ingredient, rejects a choice, or does not ask for one kind of milk.",
        }),
        "plant_alias": choice_question("Which ingredient does the speaker name in audio_0?", {
            "Soya": "Soya, soy or soya milk", "Oat": "Oat or oat milk",
            "Almond": "Almond milk", "Coconut": "Coconut milk", "None": "Other ingredient or no plant ingredient",
        }),
        "soy_oat": choice_question("What word does the speaker say in audio_0: soy, soya, oat, or another word?", {
            "Soy": "Soy, soya, or soya milk.", "Oat": "Oat or oat milk.",
            "Another word": "Anything other than oat or soy.",
        }),
        "milk_presence": choice_question("Which phrase was actually spoken in audio_0 about milk?", {
            "No milk": "Says no milk or without milk, including a request for black coffee.",
            "Milk": "Requests milk or a named type of milk.",
            "Different words": "Words that do not say no milk, without milk, black, or any milk option.",
        }),
        "plain_words": choice_question("What words does the speaker say in audio_0?", {
            "No milk": "No milk.", "Without milk": "Without milk.", "Black": "Black coffee or black.",
            "A kind of milk": "Names a type of milk.", "Other words": "Some other words.",
        }),
        "black": choice_question("Does the speaker want the coffee black or with milk in audio_0?", {
            "Black": "Explicitly says no milk, without milk, or black.",
            "With milk": "Requests a milk type or says milk with an ingredient.",
            "Other": "Something other than a milk choice.",
        }),
    }


# Separate plant ingredients from similarly sounding dairy phrases inside the
# Arabic choice head. The ordering menu and its valid options stay the same.
AR_PLANT_MILK = {
    "Oat milk": ("شوفان", "شوفان أو الشوفان"),
    "Soy milk": ("صويا", "صويا أو الصويا"),
    "Almond milk": ("لوز", "لوز أو اللوز"),
    "Coconut milk": ("جوز الهند", "جوز الهند"),
}
AR_DAIRY_MILK = {
    "Whole milk": ("كامل الدسم", "حليب كامل الدسم أو حليب عادي"),
    "Skim milk": ("خالي الدسم", "حليب خالي الدسم أو منزوع الدسم"),
    "Lactose-free milk": ("خالٍ من اللاكتوز", "حليب خالٍ من اللاكتوز"),
}


def arabic_milk_questions():
    commands = VOICE_COMMANDS["ar"]
    other = ("غير متعلق", "صمت أو ضوضاء أو يتحدث عن شيء آخر")
    back = commands["back"]
    no_milk = ("بدون حليب", "بدون حليب، بلا حليب، أو قهوة سادة")
    groups = {"plant": "حليب نباتي", "dairy": "حليب ألبان", "black": no_milk[0]}
    route = {
        groups["plant"]: "قال شوفان، صويا، لوز، أو جوز الهند",
        groups["dairy"]: "قال حليب عادي، كامل الدسم، خالي الدسم، أو خالٍ من اللاكتوز",
        no_milk[0]: no_milk[1],
        back[0]: back[1],
        other[0]: other[1],
    }
    keys = {key: value for value, (key, _) in {**AR_PLANT_MILK, **AR_DAIRY_MILK}.items()}
    questions = {
        "route": choice_question("أي فئة مما يأتي تصف طلب الحليب الذي نطق به المتحدث في audio_0؟", route),
        "plant": choice_question(
            "أي مكوّن بالتحديد نطقه المتحدث في audio_0؟ صويا أم شوفان أم لوز أم جوز الهند؟",
            [*AR_PLANT_MILK.values(), other],
        ),
        "dairy": choice_question("ما العبارة التي نطقها المتحدث في audio_0؟", [*AR_DAIRY_MILK.values(), no_milk, back, other]),
        "dairy_words": choice_question("أي عبارة نطقها المتحدث عن الحليب في audio_0؟", {
            "كامل": "كامل الدسم أو حليب عادي",
            "منزوع الدسم": "قال منزوع الدسم أو خالي الدسم",
            "بدون لاكتوز": "قال خال من اللاكتوز أو بدون لاكتوز",
            "شيء آخر": "لم يذكر دسم الحليب أو اللاكتوز",
        }),
        "pair": choice_question("هل يقول المتحدث شوفان أم صويا في audio_0؟", [
            (key, "المتحدث يقول حليب " + desc)
            for key, desc in (AR_PLANT_MILK["Oat milk"], AR_PLANT_MILK["Soy milk"])
        ] + [other]),
    }
    return questions, groups, keys


def public_menu():
    return {
        "locales": [{"id": key, "label": label, "dir": direction} for key, (label, direction) in LOCALES.items()],
        "steps": [
            {
                "id": key,
                "title": step["title"],
                "prompt": step["prompt"],
                "options": [{name: opt[name] for name in ("id", "label", "image")} for opt in step["options"]],
            }
            for key, step in STEPS.items()
        ],
        "recipes": RECIPES,
    }
