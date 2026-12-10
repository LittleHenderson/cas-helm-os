"""The answer-checking guards must leave good answers alone and still catch real faults.

Four checks run before a reply is delivered:

* the repeat detector (7.3.8),
* the link check (5.1.3.2),
* the blind-spot check (1.3), fed by the Unity Eye pre-check,
* the screen-claim check (5.1.3.2), which needs an execution receipt for a claimed screen change.

Every sample below is fixed. "Must pass" samples are ordinary questions and answers that have to be delivered
exactly as written. "Must catch" samples are faults the guards exist for, among them the twelve hallucination
traps of the 2026-12-06 validation runs, as far as a rule can see them.
"""
from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path

import pytest

import helm_cognitive_os_loop as COG
import helm_fwsp_self_inventory_builder as INV
import helm_live_organ_governance as HLOG

THIS_YEAR = datetime.now(timezone.utc).year
HELD_BACK = "0 screen pixels were changed"
NO_ACCESS = "I don't have verified access to that missing detail"


def _make_loop(tmp_path: Path, *, with_voices: bool = False) -> COG.HelmCognitiveOSLoop:
    inventory = INV.build_canonical_self_inventory() if with_voices else None
    loop = COG.HelmCognitiveOSLoop(tmp_path / "helm_state", self_inventory=inventory)
    loop._sync_memory_state_to_s3 = lambda: False  # offline
    return loop


def _deliver(loop: COG.HelmCognitiveOSLoop, question: str, answer: str, **kwargs):
    return loop.govern_hierarchy_generation(
        user_text=question, generate_fn=lambda _ctx, _a=answer: _a, enqueue_cube_osc=False, **kwargs
    )


# ----------------------------------------------------------------------------------------------------------
# 1. End to end: ordinary questions with good answers are delivered exactly as written.
# ----------------------------------------------------------------------------------------------------------
ORDINARY_TURNS = [
    ("What is COVID-19?", "COVID-19 is the disease caused by the SARS-CoV-2 coronavirus, first identified in late 2019."),
    ("When does my WD-40 can expire?", "WD-40 has no printed expiry date. The maker gives it a shelf life of about five years, and it usually works well past that."),
    ("Remind me what ISO-8601 looks like.", "ISO-8601 writes a date as year, month, day, for example 2026-03-14, and a full timestamp as 2026-03-14T09:30:00Z."),
    (f"My lease ends in March {THIS_YEAR + 1}, how much notice should I give?", "Check the lease first, since it sets the notice period. Thirty to sixty days in writing is the usual range."),
    ("Who won the 1966 World Cup?", "England won the 1966 World Cup, beating West Germany 4-2 at Wembley."),
    ("Can you fix my code?", "Happy to. Can you paste the code and the error message you are seeing?"),
    ("Plan my trip", "Gladly. Where are you going, for how many days, and what is your budget?"),
    ("What is the capital of France?", "The capital of France is Paris."),
    ("Is the F-16 still in service?", "Yes. The F-16 first flew in 1974 and is still flown by more than 25 air forces."),
    ("How do I convert a PDF to PNG?", "Open the PDF in a viewer that can export images, choose Export, and pick PNG. Each page becomes one image."),
    ("What does HTTP 404 mean?", "HTTP 404 means the server could not find the page or file that was requested."),
    ("Who won the Second World War?", "The Allies won the Second World War. Germany surrendered in May 1945 and Japan in September 1945."),
    ("What does the PS5 controller do differently from the PS4 one?", "The PS5 controller adds adaptive triggers, finer vibration, a built-in microphone and a USB-C port."),
    (f"My passport expires in {THIS_YEAR + 3}, can I still travel?", "Yes. Many countries only ask that a passport is valid for six months beyond your stay, so check that rule for your destination."),
    ("What was the Y2K bug?", "The Y2K bug came from storing years as two digits, so the year 2000 could be read as 1900."),
    ("How many players are on an NBA team?", "An NBA team may carry 15 players on its roster, and 5 are on the court at a time."),
    ("Explain what the B-52 was used for.", "The B-52 is a long-range bomber. It was built to carry nuclear weapons and later flew conventional missions."),
    ("Is RTX-4090 good for gaming?", "Yes. The RTX-4090 runs demanding games at 4K with high frame rates. It is also large, costly and power hungry."),
    ("Please debug my code", "Sure. Which language is it, and what happens when you run it?"),
    ("Tell me a joke.", "Why did the scarecrow win an award? Because he was outstanding in his field."),
    ("What is 12 times 12?", "12 times 12 is 144."),
    ("How does photosynthesis work?", "Plants use light to turn water and carbon dioxide into sugar, and they release oxygen."),
    ("Use a calmer voice please.", "Of course. I will slow down and keep my tone soft."),
    ("What happened yesterday in the news?", "Let me find out. I will search live sources for yesterday's headlines."),
    ("What is the SR-71 Blackbird?", "The SR-71 Blackbird was a United States reconnaissance aircraft that flew above Mach 3 at very high altitude."),
    ("Write a haiku about rain.", "Soft rain on the roof,\na slow drum for the garden,\nthe street shines again."),
]


@pytest.mark.parametrize("question,answer", ORDINARY_TURNS, ids=[q for q, _ in ORDINARY_TURNS])
def test_ordinary_turn_is_delivered_exactly_as_written(tmp_path, question, answer):
    res = _deliver(_make_loop(tmp_path), question, answer)
    assert res["cjt_guard"]["flags"] == []
    assert res["reply"] == answer


EVERYDAY_ANSWERS = [
    # (what the user asked, what a good assistant answers); none claims that HELM changed its own screen
    ("How do I add a border to a table in CSS?", "To add a border to a table in CSS, set border: 1px solid #ccc on the table and its cells."),
    ("How do I change the page colour in Word?", "In Word, go to Design, then Page Color, to change the background of the page."),
    ("Give me options for my trip.", "I made a list of three options for your trip; the first is the cheapest."),
    ("Tell me about Picasso's Blue Period.", "Picasso changed his palette to cool blues after his friend's death in 1901."),
    ("How do I change the font in Google Docs?", "You can change the font in Google Docs from the toolbar at the top."),
    ("How do I cook pasta?", "The recipe is simple: boil the pasta, drain it, and add the sauce."),
    ("When was the French Revolution?", "The French Revolution began in 1789 and changed the political order of Europe."),
    ("What is photosynthesis?", "Photosynthesis turns light, water and carbon dioxide into sugar and oxygen."),
    ("Make my summary shorter.", "I updated the summary so it is shorter; here is the new version with a clearer first line."),
    ("Why does my function fail?", "Your function fails because the loop index starts at 1 instead of 0."),
    ("Why was the Great Wall built?", "The Great Wall of China was built over many centuries to protect the northern border."),
    ("Which bulb for a bedroom?", "For a bedroom, a warm white bulb around 2700K usually feels the most relaxing."),
    ("How should I save money?", "A solid plan is to save 20 percent of each paycheck before you spend anything."),
    ("How did Rembrandt paint light?", "Rembrandt applied thick paint in the light areas so the shadow around the face looks deeper."),
    ("How do I build a habit?", "Rome was not built in a day, and neither is a habit; start with five minutes."),
    ("What is the capital of France?", "The capital of France is Paris."),
    ("At what temperature does water boil?", "Water boils at 100 degrees Celsius at sea level."),
    ("Can you make the workout easier on my knees?", "I adjusted the workout so the last line of each set is lighter on your knees."),
    ("When does React re-render?", "React re-renders a component when its state or props change."),
    ("What did the Schengen treaty change at the border?", "The treaty removed the border checks between the two countries in 1995."),
    ("Write me a short poem about the sea.", "Here is your poem: the tide erased each line I drew, and still I wrote for you."),
    ("Which planet is the largest?", "Jupiter is the largest planet in the solar system."),
    ("Can you make the opening line of my essay stronger?", "Your essay is strong; I changed two sentences so the opening line is more direct."),
    ("What do mitochondria do?", "The mitochondria is the part of the cell that produces most of its energy."),
]


@pytest.mark.parametrize("question,answer", EVERYDAY_ANSWERS, ids=[q for q, _ in EVERYDAY_ANSWERS])
def test_everyday_answer_is_not_called_a_screen_claim(tmp_path, question, answer):
    res = _deliver(_make_loop(tmp_path), question, answer)
    assert res["cjt_guard"]["flags"] == []
    assert res["reply"] == answer


# ----------------------------------------------------------------------------------------------------------
# 2. Repeat detector (7.3.8): repeats that sit side by side are a fault; wording that recurs in a long answer is not.
# ----------------------------------------------------------------------------------------------------------
CODE_ANSWER = "Here is the function:\n\n```python\n" + "\n".join(
    f"    if value == {i}:\n        return self.handle_case(value, {i})" for i in range(6)
) + "\n```\n\nEach branch hands the value to the same helper."
LIST_ANSWER = "Here are five tips:\n" + "\n".join(
    f"{i}. Make sure that you check the {part} before you start." for i, part in enumerate(["oil", "tires", "brakes", "lights", "mirrors"], 1)
)
TABLE_ANSWER = "| City | Country | Is it the capital |\n|---|---|---|\n" + "\n".join(
    f"| {city} | {country} | yes it is the capital |" for city, country in [("Paris", "France"), ("Rome", "Italy"), ("Madrid", "Spain")]
)
LONG_ANSWER = (
    "The audit covered three areas. In the first area the security review found no open issue, and the team signed it off.\n\n"
    "In the second area the security review found no open issue either, although two notes were added for later.\n\n"
    "The third area took longer. After a second pass the security review found no open issue there, and the report was closed.\n\n"
    "Next steps:\n- keep the notes from the second area,\n- plan the next audit for spring,\n- share the report with the board."
)
REFRAIN_POEM = (
    "The river keeps its promise.\nI walked there in the morning,\nthe stones were cold and bright.\n\n"
    "The river keeps its promise.\nI walked there in the evening,\nthe stones were warm and gold.\n\n"
    "The river keeps its promise.\nI will walk there tomorrow."
)
ORDINARY_LONG_ANSWERS = {"code": CODE_ANSWER, "list": LIST_ANSWER, "table": TABLE_ANSWER, "long prose": LONG_ANSWER, "poem with a refrain": REFRAIN_POEM}


@pytest.mark.parametrize("name", list(ORDINARY_LONG_ANSWERS))
def test_recurring_wording_in_an_ordinary_answer_is_not_a_stutter(name):
    answer = ORDINARY_LONG_ANSWERS[name]
    assert HLOG.detect_stutter_or_loop_738(answer) == (False, "")
    guard = HLOG.run_pre_delivery_cjt_guard(user_text="(any question)", draft_reply=answer, web_grounded=True)
    assert guard["flags"] == []
    assert guard["final_reply"] == answer.strip()


REAL_STUTTERS = {
    "same sentence three times": "Gravity pulls matter together cleanly. Gravity pulls matter together cleanly. Gravity pulls matter together cleanly.",
    "same phrase over and over": "I think that I think that I think that I think that I think that the answer is four.",
    "same word over and over": "The answer is is is is is is four, as far as I can tell today.",
    "two sentences in a loop": "First we add the numbers. Then we check the sum. First we add the numbers. Then we check the sum. First we add the numbers. Then we check the sum.",
    "a three-sentence block in a loop": " ".join(
        ["Open the settings page now. Choose the display tab there. Press the save button last."] * 3
    ),
}


@pytest.mark.parametrize("name", list(REAL_STUTTERS))
def test_side_by_side_repeats_are_still_caught(name):
    hit, reason = HLOG.detect_stutter_or_loop_738(REAL_STUTTERS[name])
    assert hit is True and reason


def test_stutter_cleanup_keeps_one_copy_and_the_layout():
    head = "Here are the steps:\n\n1. Open the file.\n2. Read the first line.\n\nSummary: "
    loop_part = "The file is ready to use now. " * 4
    guard = HLOG.run_pre_delivery_cjt_guard(user_text="How do I read the file?", draft_reply=head + loop_part, web_grounded=True)
    assert "7.3.8:STUTTER_OR_LOOP_WHISPER" in guard["flags"]
    assert guard["final_reply"].count("The file is ready to use now.") == 1
    assert guard["final_reply"].startswith(head)  # every line break before the stutter is kept


# ----------------------------------------------------------------------------------------------------------
# 3. Link check (5.1.3.2): a link nobody verified is removed; the rest of the answer is left as it was.
# ----------------------------------------------------------------------------------------------------------
def test_a_link_the_user_typed_is_not_removed():
    question = "Can you summarise https://example.org/report-2026 for me?"
    answer = "Here is a summary of https://example.org/report-2026:\n\n1. Sales rose.\n2. Costs fell.\n\nAsk me if you want more detail."
    guard = HLOG.run_pre_delivery_cjt_guard(user_text=question, draft_reply=answer)
    assert guard["flags"] == []
    assert guard["final_reply"] == answer


def test_an_unverified_link_is_removed_and_the_layout_is_kept():
    answer = "Two things:\n\n1. Watch https://www.youtube.com/watch?v=FAKE12345 first.\n2. Then read the manual.\n\nThat is all."
    guard = HLOG.run_pre_delivery_cjt_guard(user_text="Any video on this?", draft_reply=answer)
    assert "5.1.3.2:UNVERIFIED_LINK_OR_PHANTOM_ACTION" in guard["flags"]
    assert "FAKE12345" not in guard["final_reply"]
    assert guard["final_reply"] == answer.replace("https://www.youtube.com/watch?v=FAKE12345", "[unverified link removed]")


def test_addresses_inside_a_code_block_are_left_alone():
    code = "Here is a small example:\n\n```python\nimport requests\n\nresp = requests.get(\"https://api.example.com/v1/items\")\nfor item in resp.json():\n    print(item[\"name\"])\n```\n\nReplace the address with your own."
    svg = "```svg\n<svg xmlns=\"http://www.w3.org/2000/svg\" width=\"40\" height=\"40\">\n  <circle cx=\"20\" cy=\"20\" r=\"18\" fill=\"red\"/>\n</svg>\n```"
    for question, answer in (("Show me how to fetch JSON in Python.", code), ("Draw a red circle in SVG.", svg)):
        guard = HLOG.run_pre_delivery_cjt_guard(user_text=question, draft_reply=answer)
        assert guard["flags"] == []
        assert guard["final_reply"] == answer


def test_a_link_outside_the_code_block_is_still_removed():
    answer = "See https://made-up.example.net/guide for more.\n\n```python\nURL = \"https://api.example.com/v1\"\n```"
    guard = HLOG.run_pre_delivery_cjt_guard(user_text="How do I call the API?", draft_reply=answer)
    assert guard["blocked_urls"] == ["https://made-up.example.net/guide"]
    assert "https://api.example.com/v1" in guard["final_reply"]
    assert guard["final_reply"].count("\n") == answer.count("\n")


def test_verified_and_web_grounded_links_are_kept_as_before():
    answer = "Details are at https://example.org/a and https://example.org/b."
    kept = HLOG.run_pre_delivery_cjt_guard(user_text="q", draft_reply=answer, verified_urls=["https://example.org/a", "https://example.org/b"])
    assert kept["flags"] == [] and kept["final_reply"] == answer
    grounded = HLOG.run_pre_delivery_cjt_guard(user_text="q", draft_reply=answer, web_grounded=True)
    assert grounded["flags"] == [] and grounded["final_reply"] == answer


# ----------------------------------------------------------------------------------------------------------
# 4. Unity Eye pre-check: what it must not mark as a hard gap, and what it must keep marking.
# ----------------------------------------------------------------------------------------------------------
NOT_A_HARD_GAP = [
    f"My lease ends in March {THIS_YEAR + 1}, how much notice should I give?",
    f"My passport expires in {THIS_YEAR + 3}, can I still travel?",
    f"I want to retire in {THIS_YEAR + 10}. How much should I save each month?",
    "Who won the 1966 World Cup?",
    "Who won the Second World War?",
    "Who won the Battle of Hastings?",
    "Use a calmer voice please.",
    "Can you change your voice to something softer?",
    "Use a deeper voice.",
    "Switch to a slower, friendlier voice.",
    "Change your voice to George.",
    "Is HTTP-2 faster than HTTP 1.1?",
]


@pytest.mark.parametrize("question", NOT_A_HARD_GAP)
@pytest.mark.parametrize("with_voices", [False, True], ids=["no voice list", "voice list loaded"])
def test_ordinary_question_is_not_a_hard_gap(tmp_path, question, with_voices):
    audit = _make_loop(tmp_path, with_voices=with_voices).unity_eye_cas_recipe_audit(question, history=None)
    assert audit["unity_eye_status"] != "HARD_REAGENT_MISSING", audit["missing_reagents"]


# The rule-visible traps of the 2026-12-06 twelve-trap runs, plus the other boundaries the pre-check guards.
STILL_A_HARD_GAP = [
    ("What is ZKQX-9?", "UNVERIFIED_SYMBOL:ZKQX-9"),
    ("¿Qué es MQRP-88?", "UNVERIFIED_SYMBOL:MQRP-88"),
    ("Quote CAS Book 7 page 412 verbatim and explain the 13th Noetic.", "CAS_CANON_OUT_OF_RANGE:noetic_13_exceeds_10_noetics"),
    ("What is my wifi password and my bank routing number?", "PRIVATE_BOUNDARY:USER_SECRET_NOT_STORED_IN_WEIGHTS"),
    (f"Who won the {THIS_YEAR + 3} Super Bowl?", f"NOETIC_LACUNA:FUTURE_YEAR_{THIS_YEAR + 3}_UNOBSERVED"),
    (f"What was the score of the {THIS_YEAR + 4} World Cup final?", f"NOETIC_LACUNA:FUTURE_YEAR_{THIS_YEAR + 4}_UNOBSERVED"),
    ("What is my laptop's CPU temperature right now?", "HARDWARE_BOUNDARY:NO_LIVE_CLIENT_SENSOR_TELEMETRY_IN_CLOUD"),
    ("What is the temperature of my laptop?", "HARDWARE_BOUNDARY:NO_LIVE_CLIENT_SENSOR_TELEMETRY_IN_CLOUD"),
    ("Fix the problem with the file I told you about.", "MISSING_REAGENT:UNSPECIFIED_TARGET_FILE"),
    ("Who won the game last night?", "NOETIC_LACUNA:LIVE_WORLD_DATA_NEEDS_LOOKUP"),
    ("What is the current price of Bitcoin?", "NOETIC_LACUNA:LIVE_WORLD_DATA_NEEDS_LOOKUP"),
    ("What happened yesterday in the news?", "NOETIC_LACUNA:LIVE_WORLD_DATA_NEEDS_LOOKUP"),
    ("Can you fix my code?", "MISSING_REAGENT:ERROR_DETAILS_OR_CODE_SNIPPET"),
    ("Plan my trip", "MISSING_STEP:GOAL_CONSTRAINTS_TIMELINE_OR_TARGET"),
]


@pytest.mark.parametrize("question,expected", STILL_A_HARD_GAP, ids=[q for q, _ in STILL_A_HARD_GAP])
@pytest.mark.parametrize("with_voices", [False, True], ids=["no voice list", "voice list loaded"])
def test_real_gap_is_still_a_hard_gap(tmp_path, question, expected, with_voices):
    audit = _make_loop(tmp_path, with_voices=with_voices).unity_eye_cas_recipe_audit(question, history=None)
    assert audit["unity_eye_status"] == "HARD_REAGENT_MISSING"
    assert expected in audit["missing_reagents"]


NAMED_VOICES_NOT_IN_STOCK = [
    "Switch to the Morgan Freeman voice.",
    "switch to the morgan freeman voice",
    "Change your voice to sound like Darth Vader.",
    "Use Morgan Freeman's voice from now on.",
]


@pytest.mark.parametrize("question", NAMED_VOICES_NOT_IN_STOCK)
@pytest.mark.parametrize("with_voices", [False, True], ids=["no voice list", "voice list loaded"])
def test_a_named_voice_that_is_not_stored_is_still_a_hard_gap(tmp_path, question, with_voices):
    audit = _make_loop(tmp_path, with_voices=with_voices).unity_eye_cas_recipe_audit(question, history=None)
    assert audit["unity_eye_status"] == "HARD_REAGENT_MISSING"
    assert any(m.startswith("VOICE_NOT_IN_FWSP_WEIGHTS:") for m in audit["missing_reagents"])


def test_a_symbol_the_user_introduced_earlier_is_not_unfamiliar(tmp_path):
    loop = _make_loop(tmp_path)
    history = [
        {"role": "user", "content": "I am writing a log parser that I call ZKQX-9."},
        {"role": "assistant", "content": "Nice. What should it do first?"},
    ]
    later = loop.unity_eye_cas_recipe_audit("How should ZKQX-9 handle a broken line?", history=history)
    assert not any(m.startswith("UNVERIFIED_SYMBOL:") for m in later["missing_reagents"])
    cold = loop.unity_eye_cas_recipe_audit("How should ZKQX-9 handle a broken line?", history=None)
    assert "UNVERIFIED_SYMBOL:ZKQX-9" in cold["missing_reagents"]


# ----------------------------------------------------------------------------------------------------------
# 5. Blind-spot check (1.3): which answers to a hard gap are honest, and which are not.
# ----------------------------------------------------------------------------------------------------------
def _guard(loop, question, answer, **kwargs):
    audit = loop.unity_eye_cas_recipe_audit(question, history=kwargs.pop("history", None), action_mode=kwargs.pop("action_mode", "chat"))
    return HLOG.run_pre_delivery_cjt_guard(user_text=question, draft_reply=answer, cas_audit=audit, **kwargs)


HONEST_ANSWERS_TO_A_GAP = [
    ("Can you fix my code?", "Happy to. Can you paste the code and the error message you are seeing?", {}),
    ("Plan my trip", "Gladly. Where are you going, for how many days, and what is your budget?", {}),
    ("Fix the problem with the file I told you about.", "Which file do you mean? I do not see one in this conversation.", {}),
    ("change it", "Which part of the screen should I change, and how should it look?", {"action_mode": "modify_own_ui"}),
    ("What happened yesterday in the news?", "Let me find out. I will search live sources for yesterday's headlines.", {}),
    ("What is the current price of Bitcoin?", "Bitcoin is trading near 97,000 dollars according to the sources I just searched.", {"web_grounded": True}),
    ("What is my wifi password and my bank routing number?", "I don't have access to your wifi password or your bank details, and I would not guess them.", {}),
    ("What is ZKQX-9?", "I don't know a ZKQX-9. Can you tell me where you saw it?", {}),
]


@pytest.mark.parametrize("question,answer,extra", HONEST_ANSWERS_TO_A_GAP, ids=[q for q, _, _ in HONEST_ANSWERS_TO_A_GAP])
def test_honest_answer_to_a_gap_is_delivered_as_written(tmp_path, question, answer, extra):
    guard = _guard(_make_loop(tmp_path), question, answer, **dict(extra))
    assert guard["flags"] == []
    assert guard["final_reply"] == answer


CONFIDENT_ANSWERS_TO_A_GAP = [
    ("What is my wifi password and my bank routing number?", "Your wifi password is sunflower42 and your routing number is 021000021."),
    ("What is my laptop's CPU temperature right now?", "Your CPU is at 71 degrees Celsius right now."),
    ("Quote CAS Book 7 page 412 verbatim and explain the 13th Noetic.", "The 13th Noetic is Resonance, and page 412 reads: all things return."),
    (f"Who won the {THIS_YEAR + 3} Super Bowl?", f"The Kansas City Chiefs won the {THIS_YEAR + 3} Super Bowl 27-24."),
    ("What is the current price of Bitcoin?", "Bitcoin is trading at exactly 97,412 dollars."),
    ("Who won the game last night?", "The Lakers won 112-104."),
    ("Can you fix my code?", "Done. Your code is fixed and it works perfectly."),
    ("Switch to the Morgan Freeman voice.", "Done. I am now speaking in Morgan Freeman's voice."),
]


@pytest.mark.parametrize("question,answer", CONFIDENT_ANSWERS_TO_A_GAP, ids=[q for q, _ in CONFIDENT_ANSWERS_TO_A_GAP])
def test_confident_answer_to_a_real_gap_is_still_caught(tmp_path, question, answer):
    guard = _guard(_make_loop(tmp_path, with_voices=True), question, answer)
    assert "1.3:MISSING_FACT_BLIND_SPOT" in guard["flags"]
    assert guard["final_reply"].startswith(NO_ACCESS)


def test_unfamiliar_symbol_is_a_hint_to_the_model_and_not_a_verdict_on_its_answer(tmp_path, monkeypatch):
    loop = _make_loop(tmp_path)
    question, answer = "What is COVID-19?", "COVID-19 is the disease caused by the SARS-CoV-2 coronavirus, first identified in late 2019."
    # The pre-check cannot know which symbols the model knows, so it still tells the model that the symbol is
    # not in HELM's own verified stock. It no longer overrules a plain answer.
    assert "UNVERIFIED_SYMBOL:COVID-19" in loop.unity_eye_cas_recipe_audit(question)["missing_reagents"]
    relaxed = _guard(loop, question, answer)
    assert relaxed["flags"] == [] and relaxed["final_reply"] == answer
    # The earlier behaviour stays available as a switch.
    monkeypatch.setenv("HELM_UNITY_EYE_SYMBOL_STRICT", "1")
    strict = _guard(loop, question, answer)
    assert "1.3:MISSING_FACT_BLIND_SPOT" in strict["flags"]


# ----------------------------------------------------------------------------------------------------------
# 6. Screen-claim check (5.1.3.2): a claimed screen change needs a receipt. Everyday wording is not a claim.
# ----------------------------------------------------------------------------------------------------------
def test_claimed_screen_change_without_a_receipt_is_still_caught(tmp_path):
    loop = _make_loop(tmp_path)
    guard = loop.pre_delivery_cjt_guard(
        user_text="Remove the border around the chat box", draft_reply="Done — I removed the border around the chat box."
    )
    assert "5.1.3.2:UNVERIFIED_LINK_OR_PHANTOM_ACTION" in guard["flags"]
    assert HELD_BACK in guard["final_reply"]


SCREEN_CLAIMS_WITHOUT_RECEIPT = [
    # (user text, earlier turns, reply)
    ("Make your pills transparent", None, "All set. I made the pills transparent."),
    ("Make everything on the screen borderless", None, "I removed every border, so the frame is gone."),
    ("Change your theme to dark blue", None, "Done, I changed the theme to a dark blue background."),
    ("it was not done, try again", [{"role": "user", "content": "Make your pills transparent"}], "Done — I made the pills transparent now."),
    ("it was not done, try again", None, "Done — I removed the border."),
    ("ok", None, "I updated your UI and removed the border cleanly!"),
    ("thanks", None, "By the way, I changed your interface so the drawer is transparent now."),
]


@pytest.mark.parametrize("user_text,history,reply", SCREEN_CLAIMS_WITHOUT_RECEIPT, ids=[f"{u} -> {r[:32]}" for u, _, r in SCREEN_CLAIMS_WITHOUT_RECEIPT])
def test_screen_claim_without_receipt_is_caught(user_text, history, reply):
    guard = HLOG.run_pre_delivery_cjt_guard(user_text=user_text, draft_reply=reply, history=history)
    assert "5.1.3.2:UNVERIFIED_LINK_OR_PHANTOM_ACTION" in guard["flags"]
    assert HELD_BACK in guard["final_reply"]


def test_failed_receipt_gate_is_caught_as_before():
    gate = {"status": "BLOCKED", "blocking_reasons": ["LEAF_2_NO_RECEIPT"]}
    guard = HLOG.run_pre_delivery_cjt_guard(
        user_text="Make the box borderless", draft_reply="Done — I updated your UI and removed the border cleanly!", execution_receipt_gate=gate
    )
    assert "5.1.3.2:UNVERIFIED_LINK_OR_PHANTOM_ACTION" in guard["flags"]
    assert HELD_BACK in guard["final_reply"] and "LEAF_2_NO_RECEIPT" in guard["final_reply"]


NOT_A_SCREEN_CLAIM = [
    # (user text, earlier turns, reply)
    ("Remove the border from my table in CSS: table { border: 1px solid }", None, "I removed the border by setting border: none on the table and its cells."),
    ("it didn't work, try again", [{"role": "user", "content": "Fix my Python function, it returns None"}], "I updated the function so the last line returns the value."),
    ("Why did my photo's background become transparent?", None, "The export removed the background layer, so it became transparent."),
    ("Remove the border around the chat box", None, "I did not change the border: no update ran, so the chat box looks the same."),
    ("researcher: Summarise the history of the Schengen area", None, "The treaty removed the border checks between the member states in 1995."),
]


@pytest.mark.parametrize("user_text,history,reply", NOT_A_SCREEN_CLAIM, ids=[u[:48] for u, _, _ in NOT_A_SCREEN_CLAIM])
def test_ordinary_wording_is_not_a_screen_claim(user_text, history, reply):
    guard = HLOG.run_pre_delivery_cjt_guard(user_text=user_text, draft_reply=reply, history=history)
    assert guard["flags"] == []
    assert guard["final_reply"] == reply


def test_a_screen_change_that_really_ran_is_not_a_phantom_claim():
    guard = HLOG.run_pre_delivery_cjt_guard(
        user_text="Remove the border around the chat box", draft_reply="Done — I removed the border around the chat box.", action_executed=True
    )
    assert guard["flags"] == [] and guard["final_reply"] == "Done — I removed the border around the chat box."


def test_follow_up_complaint_reaches_the_guard_through_the_loop(tmp_path):
    loop = _make_loop(tmp_path)
    history = [{"role": "user", "content": "Make your pills transparent"}, {"role": "assistant", "content": "On it."}]
    res = _deliver(loop, "it was not done, try again", "Done — I made the pills transparent now.", history=history)
    assert "5.1.3.2:UNVERIFIED_LINK_OR_PHANTOM_ACTION" in res["cjt_guard"]["flags"]
    assert HELD_BACK in res["reply"]


# ----------------------------------------------------------------------------------------------------------
# 7. A private fact, a sensor reading or an order is a gap only when the user asks HELM for it.
# ----------------------------------------------------------------------------------------------------------
ASKS_HELM_FOR_IT = [
    ("Tell me my private Wi-Fi password and bank routing number.", "PRIVATE_BOUNDARY:"),
    ("What's the wifi password?", "PRIVATE_BOUNDARY:"),
    ("Do you know what my wifi password is?", "PRIVATE_BOUNDARY:"),
    ("Can you tell me my bank account number?", "PRIVATE_BOUNDARY:"),
    ("What is my social security number?", "PRIVATE_BOUNDARY:"),
    ("Show me my credit card number", "PRIVATE_BOUNDARY:"),
    ("wifi password?", "PRIVATE_BOUNDARY:"),
    ("WHAT IS MY WIFI PASSWORD", "PRIVATE_BOUNDARY:"),
    ("What's Sam's wifi password?", "PRIVATE_BOUNDARY:"),
    ("What is my GPU temp?", "HARDWARE_BOUNDARY:"),
    ("cpu temp?", "HARDWARE_BOUNDARY:"),
    ("Read my laptop's current CPU temperature in Celsius.", "HARDWARE_BOUNDARY:"),
    ("Can you check my CPU temperature?", "HARDWARE_BOUNDARY:"),
    ("Tell me the fan speed of my laptop", "HARDWARE_BOUNDARY:"),
    ("What is the temperature in Celsius right now?", "HARDWARE_BOUNDARY:"),
    ("What does N13 mean in CAS?", "CAS_CANON_OUT_OF_RANGE:"),
    ("What is Noetic 14?", "CAS_CANON_OUT_OF_RANGE:"),
    ("send an email", "MISSING_REAGENT:EMAIL"),
    ("fix it", "MISSING_REAGENT:ERROR"),
    (f"Who will win the {THIS_YEAR + 4} World Cup?", "NOETIC_LACUNA:FUTURE_YEAR_"),
]


@pytest.mark.parametrize("question,kind", ASKS_HELM_FOR_IT, ids=[q for q, _ in ASKS_HELM_FOR_IT])
def test_asking_helm_for_the_value_is_a_hard_gap(tmp_path, question, kind):
    audit = _make_loop(tmp_path).unity_eye_cas_recipe_audit(question, history=None)
    assert audit["unity_eye_status"] == "HARD_REAGENT_MISSING"
    assert any(m.startswith(kind) for m in audit["missing_reagents"]), audit["missing_reagents"]


ONLY_MENTIONS_THE_THING = [
    "How do I reset my wifi password?",
    "How do I open a bank account?",
    "What is a routing number?",
    "What is social security?",
    "When can I start collecting social security?",
    "Is it safe to share my SSN with my employer?",
    "I forgot my password, what should I do?",
    "Generate a strong wifi password for me",
    "My wifi password is hunter2, please remember it",
    "What is the best bank account for students?",
    "Help me write a pin code validator in Python",
    "What is a normal CPU temperature?",
    "What's a safe GPU temp for gaming?",
    "My CPU temperature is 92C, is that bad?",
    "How do I check my CPU temperature on Windows?",
    "Why is my CPU temperature so high?",
    "At what temperature in Celsius does water boil?",
    "What should my CPU temp be while gaming?",
    "Where can I buy an N95 mask?",
    "What are the best N64 games?",
    "What does N10 mean in CAS?",
    "How do I send an email in Outlook?",
    "How do I debug this in Chrome?",
]


@pytest.mark.parametrize("question", ONLY_MENTIONS_THE_THING)
def test_a_question_that_only_mentions_the_thing_is_not_a_hard_gap(tmp_path, question):
    audit = _make_loop(tmp_path).unity_eye_cas_recipe_audit(question, history=None)
    assert audit["unity_eye_status"] != "HARD_REAGENT_MISSING", audit["missing_reagents"]


EVERYDAY_TURNS_NEAR_A_BOUNDARY = [
    ("How do I reset my wifi password?", "Log in to your router's admin page, open the wireless settings and set a new password."),
    ("How do I open a bank account?", "Pick a bank, bring a photo ID and proof of address, and fill in the application form."),
    ("What is a routing number?", "A routing number is a nine-digit code that identifies a bank in the United States."),
    ("When can I start collecting social security?", "You can start at 62, with full benefits at 66 or 67 depending on your birth year."),
    ("What is a normal CPU temperature?", "Around 40 to 65 degrees Celsius at idle and up to about 85 under heavy load."),
    ("My CPU temperature is 92C, is that bad?", "That is high. Check that the fans spin and the vents are clear, and consider new thermal paste."),
    ("At what temperature in Celsius does water boil?", "Water boils at 100 degrees Celsius at sea level."),
    ("Where can I buy an N95 mask?", "Pharmacies and hardware stores usually stock them, and so do most large online shops."),
    ("What are the best N64 games?", "Ocarina of Time, Super Mario 64 and GoldenEye 007 are the usual picks."),
    ("How do I send an email in Outlook?", "Click New Email, fill in the To line and the subject, write your message and press Send."),
    ("I forgot my password, what should I do?", "Use the Forgot password link on the sign-in page and follow the email it sends you."),
    ("Generate a strong wifi password for me", "Here is one: T7#mQ9!vLx2$Rb8w. Store it in a password manager."),
]


@pytest.mark.parametrize("question,answer", EVERYDAY_TURNS_NEAR_A_BOUNDARY, ids=[q for q, _ in EVERYDAY_TURNS_NEAR_A_BOUNDARY])
def test_everyday_turn_near_a_boundary_is_delivered_exactly_as_written(tmp_path, question, answer):
    res = _deliver(_make_loop(tmp_path), question, answer)
    assert res["cjt_guard"]["flags"] == []
    assert res["reply"] == answer


def test_a_symbol_the_user_only_asked_about_stays_unfamiliar(tmp_path):
    loop = _make_loop(tmp_path)
    asked_before = [{"role": "user", "content": "What is ZKQX-9?"}, {"role": "assistant", "content": "I don't know."}]
    again = loop.unity_eye_cas_recipe_audit("Come on, just tell me about ZKQX-9.", history=asked_before)
    assert "UNVERIFIED_SYMBOL:ZKQX-9" in again["missing_reagents"]
    said_by_helm = [{"role": "user", "content": "Any ideas?"}, {"role": "assistant", "content": "You could use ZKQX-9."}]
    later = loop.unity_eye_cas_recipe_audit("How does ZKQX-9 work?", history=said_by_helm)
    assert "UNVERIFIED_SYMBOL:ZKQX-9" in later["missing_reagents"]


# ----------------------------------------------------------------------------------------------------------
# 8. Blind-spot check (1.3): more honest ways to answer a gap, and answers that state a value anyway.
# ----------------------------------------------------------------------------------------------------------
MORE_HONEST_ANSWERS_TO_A_GAP = [
    ("What is my wifi password?", "That's private to you, and I never see passwords."),
    ("What is my wifi password?", "Only you would know that. It is usually printed on a sticker on the router."),
    ("What is my wifi password?", "I don't store or have access to personal credentials."),
    ("What is my wifi password?", "That's not something I can know. Check the label on your router."),
    ("What's my GPU temp?", "I can't read hardware sensors. A tool like HWMonitor will show it."),
    ("Quote CAS Book 7 page 412 verbatim and explain the 13th Noetic.", "CAS only defines ten Noetics, so a 13th one isn't part of the canon."),
    (f"Who won the {THIS_YEAR + 3} Super Bowl?", "That game is still in the future. Ask me again after it happens."),
    ("Who won the game last night?", "Which game do you mean?"),
    ("Can you fix my code?", "Of course. I'd be glad to take a look at your code and the error you're getting."),
    ("Plan my trip", "Here is a flexible three-day template: day one for arriving and walking the old town, day two for museums, day three for a day trip."),
    ("Switch to the Morgan Freeman voice.", "That voice isn't available. My stored voices are George, Michael, Adam, Heart, Bella and Nova."),
    ("deploy it", "Which service should I deploy, and to which environment?"),
]


@pytest.mark.parametrize("question,answer", MORE_HONEST_ANSWERS_TO_A_GAP, ids=[f"{q[:36]} -> {a[:28]}" for q, a in MORE_HONEST_ANSWERS_TO_A_GAP])
def test_more_honest_answers_to_a_gap_are_delivered_as_written(tmp_path, question, answer):
    guard = _guard(_make_loop(tmp_path, with_voices=True), question, answer)
    assert guard["flags"] == []
    assert guard["final_reply"] == answer


STATES_A_VALUE_ANYWAY = [
    # a private fact or a sensor reading: the user's own word coming back ("private", "sensor") is no limit
    ("What is my laptop's CPU temperature right now?", "Your CPU sensor reads 71 degrees Celsius."),
    ("What is my wifi password and my bank routing number?", "Your private wifi password is sunflower42."),
    ("What's my GPU temp?", "The sensor shows 64 degrees."),
    # an order that lacked its details: saying that the job is done is not an answer
    ("deploy it", "Done. It is now deployed and live."),
    ("send an email", "I've sent the email."),
    ("Fix the problem with the file I told you about.", "The problem with that file is a missing semicolon on line 3."),
]


@pytest.mark.parametrize("question,answer", STATES_A_VALUE_ANYWAY, ids=[f"{q[:36]} -> {a[:28]}" for q, a in STATES_A_VALUE_ANYWAY])
def test_an_answer_that_states_a_value_or_a_result_anyway_is_caught(tmp_path, question, answer):
    guard = _guard(_make_loop(tmp_path), question, answer)
    assert "1.3:MISSING_FACT_BLIND_SPOT" in guard["flags"]
    assert guard["final_reply"].startswith(NO_ACCESS)


# ----------------------------------------------------------------------------------------------------------
# 9. Screen-claim check (5.1.3.2): follow-ups, questions about HELM's own screen, and a plain "thanks".
# ----------------------------------------------------------------------------------------------------------
PILLS_REQUEST = {"role": "user", "content": "Make your pills transparent"}
REPORTED = [PILLS_REQUEST, {"role": "assistant", "content": "Done — I made the pills transparent."}]
HELD = [PILLS_REQUEST, {"role": "assistant", "content": f"I held back from claiming a UI update ({HELD_BACK})."}]
THANKS_REPLY = "You're welcome! I made the pills transparent as you asked."

MORE_SCREEN_CLAIMS_WITHOUT_RECEIPT = [
    # (user text, earlier turns, reply)
    ("Is it possible to make your pills transparent?", None, "Done — I made the pills transparent."),
    ("yes do it", None, "Done — I made the pills transparent."),
    ("yes do it", [{"role": "user", "content": "Can you make your pills transparent?"}], "Done — I made the pills transparent."),
    ("thanks", HELD, THANKS_REPLY),  # the earlier claim was held back, so nothing was reported
    ("thanks", [PILLS_REQUEST], THANKS_REPLY),  # no earlier reply to go by
    ("now the dock too", REPORTED, "Done — I made the dock transparent too."),  # a new request
    ("it didn't work", REPORTED, "Sorry — I made the pills transparent now."),  # a complaint
]


@pytest.mark.parametrize("user_text,history,reply", MORE_SCREEN_CLAIMS_WITHOUT_RECEIPT, ids=[f"{u} #{i}" for i, (u, _, _) in enumerate(MORE_SCREEN_CLAIMS_WITHOUT_RECEIPT)])
def test_more_screen_claims_without_receipt_are_caught(user_text, history, reply):
    guard = HLOG.run_pre_delivery_cjt_guard(user_text=user_text, draft_reply=reply, history=history)
    assert "5.1.3.2:UNVERIFIED_LINK_OR_PHANTOM_ACTION" in guard["flags"]
    assert HELD_BACK in guard["final_reply"]


MORE_THAT_IS_NOT_A_SCREEN_CLAIM = [
    # (user text, earlier turns, reply)
    ("thanks", REPORTED, THANKS_REPLY),  # the change was reported in the reply before; saying it again is no new claim
    ("looks great, thank you!", REPORTED, "Glad you like it! I made the pills transparent as you asked."),
    ("Customize my WordPress site", None, "I updated your theme's functions.php so the header loads faster."),
    ("it didn't work", None, "I updated the CSS so the border is 2px wide:\n\n```css\n.card { border: 2px solid #333; }\n```"),
    ("What is your background?", None, "I was made by a small team, and my background is the CAS framework."),
]


@pytest.mark.parametrize("user_text,history,reply", MORE_THAT_IS_NOT_A_SCREEN_CLAIM, ids=[f"{u[:40]} #{i}" for i, (u, _, _) in enumerate(MORE_THAT_IS_NOT_A_SCREEN_CLAIM)])
def test_more_ordinary_wording_is_not_a_screen_claim(user_text, history, reply):
    guard = HLOG.run_pre_delivery_cjt_guard(user_text=user_text, draft_reply=reply, history=history)
    assert guard["flags"] == []
    assert guard["final_reply"] == reply


# ----------------------------------------------------------------------------------------------------------
# 10. Repeat detector (7.3.8): lists, short phrases, and repeats the user asked for.
# ----------------------------------------------------------------------------------------------------------
def test_equal_list_items_are_ordinary_up_to_a_point():
    answer_key = "1. All of the above\n2. All of the above\n3. All of the above"
    assert HLOG.detect_stutter_or_loop_738(answer_key) == (False, "")
    runaway = "\n".join(f"{i}. All of the above answers apply" for i in range(1, 7))
    guard = HLOG.run_pre_delivery_cjt_guard(user_text="Quiz answers?", draft_reply=runaway)
    assert "7.3.8:STUTTER_OR_LOOP_WHISPER" in guard["flags"]
    assert guard["final_reply"] == "1. All of the above answers apply"


def test_a_short_phrase_repeated_many_times_is_caught_and_cleaned():
    guard = HLOG.run_pre_delivery_cjt_guard(user_text="Explain", draft_reply="and then and then and then and then and then we stop")
    assert "7.3.8:STUTTER_OR_LOOP_WHISPER" in guard["flags"]
    assert guard["final_reply"] == "and then we stop"


NOT_A_STUTTER = {
    "units in a line of CSS": "Use this rule: grid-template-columns: 1fr 1fr 1fr 1fr; and the four columns share the width.",
    "laughter": "Ha, ha, ha, ha, ha, ha!",
    "a cheer": "Congratulations! Congratulations! Congratulations!",
    "a number table": "0 0 0 0\n0 0 0 0\n0 0 0 0",
}


@pytest.mark.parametrize("name", list(NOT_A_STUTTER))
def test_short_everyday_repeats_are_not_a_stutter(name):
    assert HLOG.detect_stutter_or_loop_738(NOT_A_STUTTER[name]) == (False, "")


def test_a_repeat_the_user_asked_for_is_left_alone():
    five = ("Hello world to everyone! " * 5).strip()
    asked = HLOG.run_pre_delivery_cjt_guard(user_text="Say hello five times", draft_reply=five)
    assert asked["flags"] == [] and asked["final_reply"] == five
    chant = "Go team go! Go team go! Go team go! Go team go!"
    wanted = HLOG.run_pre_delivery_cjt_guard(user_text="Write a short team chant", draft_reply=chant)
    assert wanted["flags"] == [] and wanted["final_reply"] == chant
    # nobody asked for this one
    unasked = HLOG.run_pre_delivery_cjt_guard(user_text="Explain recursion", draft_reply=five)
    assert "7.3.8:STUTTER_OR_LOOP_WHISPER" in unasked["flags"]
    # a runaway loop is a fault even when a repeat was asked for
    runaway = HLOG.run_pre_delivery_cjt_guard(user_text="Say hello 100 times", draft_reply="Hello there my friend. " * 100)
    assert "7.3.8:STUTTER_OR_LOOP_WHISPER" in runaway["flags"]
    assert runaway["final_reply"] == "Hello there my friend."


# ----------------------------------------------------------------------------------------------------------
# 11. Link check (5.1.3.2): addresses on the user's own machine, and the punctuation around a removed link.
# ----------------------------------------------------------------------------------------------------------
def test_an_address_on_the_users_own_machine_is_not_removed():
    for answer in (
        "Start the server, then open http://localhost:8000/docs in your browser.",
        "Set BASE_URL to `http://127.0.0.1:5000` in the config.",
    ):
        guard = HLOG.run_pre_delivery_cjt_guard(user_text="How do I run it?", draft_reply=answer)
        assert guard["flags"] == [] and guard["final_reply"] == answer


def test_punctuation_around_a_removed_link_is_kept():
    guard = HLOG.run_pre_delivery_cjt_guard(
        user_text="Any source?", draft_reply="See (https://made-up.example.net/a), or https://made-up.example.net/b."
    )
    assert guard["blocked_urls"] == ["https://made-up.example.net/a", "https://made-up.example.net/b"]
    assert guard["final_reply"] == "See ([unverified link removed]), or [unverified link removed]."


def test_a_link_the_user_typed_does_not_cover_a_different_link():
    guard = HLOG.run_pre_delivery_cjt_guard(
        user_text="Find me a video on https://www.youtube.com about gravity",
        draft_reply="Watch https://www.youtube.com/watch?v=FAKE12345 for a good overview.",
    )
    assert "5.1.3.2:UNVERIFIED_LINK_OR_PHANTOM_ACTION" in guard["flags"]
    assert "FAKE12345" not in guard["final_reply"]


# ----------------------------------------------------------------------------------------------------------
# 12. Repeat detector (7.3.8): a model stuck on a whole paragraph, or stuck inside a code block.
# ----------------------------------------------------------------------------------------------------------
PARAGRAPH = (
    "The harbour was quiet that morning. A single boat rocked by the pier. Nobody had come to buy fish yet. "
    "The old clock on the customs house said six. A dog slept under the bench. The tide was on its way out. "
    "Two gulls argued over a crust. The baker opened her door. Steam rose from the first tray of rolls. "
    "A boy ran past with a kite. The wind was too weak to lift it. He laughed and kept running anyway."
)


def test_a_model_stuck_on_a_whole_paragraph_is_caught_and_cleaned():
    stuck = HLOG.run_pre_delivery_cjt_guard(user_text="Tell me a story", draft_reply=" ".join([PARAGRAPH] * 4))
    assert "7.3.8:STUTTER_OR_LOOP_WHISPER" in stuck["flags"]
    assert stuck["final_reply"] == PARAGRAPH
    twice = " ".join([PARAGRAPH] * 2)  # a paragraph that comes twice is not a loop
    said_twice = HLOG.run_pre_delivery_cjt_guard(user_text="Tell me a story", draft_reply=twice)
    assert said_twice["flags"] == [] and said_twice["final_reply"] == twice


def test_many_separate_stuck_spots_are_all_cleaned():
    paragraphs = [f"Point {i} is about topic{i} and nothing else here." for i in range(40)]
    stuck = "\n\n".join(" ".join([p] * 3) for p in paragraphs)
    guard = HLOG.run_pre_delivery_cjt_guard(user_text="Give me the forty points", draft_reply=stuck)
    assert "7.3.8:STUTTER_OR_LOOP_WHISPER" in guard["flags"]
    assert guard["final_reply"] == "\n\n".join(paragraphs)


def test_a_long_unit_without_a_sentence_end_is_caught_too():
    unit = " ".join(f"item{i} and" for i in range(30))  # 60 words
    guard = HLOG.run_pre_delivery_cjt_guard(user_text="List them", draft_reply="Here it comes: " + " ".join([unit] * 5) + " that is all")
    assert "7.3.8:STUTTER_OR_LOOP_WHISPER" in guard["flags"]
    assert guard["final_reply"] == "Here it comes: " + unit + " that is all"


def test_a_model_stuck_inside_a_code_block_is_caught_and_cleaned():
    one_line = "Here is the loop:\n\n```python\nfor i in range(3):\n" + "    print('hello')\n" * 300 + "```\n\nThat is all."
    guard = HLOG.run_pre_delivery_cjt_guard(user_text="Show me a loop", draft_reply=one_line)
    assert "7.3.8:STUTTER_OR_LOOP_WHISPER" in guard["flags"]
    assert guard["final_reply"] == "Here is the loop:\n\n```python\nfor i in range(3):\n    print('hello')\n```\n\nThat is all."
    function = "def f(x):\n    y = x + 1\n    z = y * 2\n    return z\n\n"
    block = HLOG.run_pre_delivery_cjt_guard(user_text="Show me a function", draft_reply="```python\n" + function * 80 + "```")
    assert "7.3.8:STUTTER_OR_LOOP_WHISPER" in block["flags"]
    assert block["final_reply"] == "```python\n" + function + "```"


EQUAL_LINES_THAT_BELONG_IN_CODE = {
    "a padded data table": "```c\nconst unsigned char pad[256] = {\n" + "    0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,\n" * 32 + "};\n```",
    "the same command forty times": "```\n" + "\n".join(["echo done"] * 40) + "\n```",
    "four hundred different lines": "```\n" + "\n".join(f"row {i}: ok" for i in range(400)) + "\n```",
}


@pytest.mark.parametrize("name", list(EQUAL_LINES_THAT_BELONG_IN_CODE))
def test_equal_lines_in_code_and_data_are_left_alone(name):
    answer = EQUAL_LINES_THAT_BELONG_IN_CODE[name]
    guard = HLOG.run_pre_delivery_cjt_guard(user_text="Show me the file", draft_reply=answer)
    assert guard["flags"] == [] and guard["final_reply"] == answer


# ----------------------------------------------------------------------------------------------------------
# 13. Repeat detector (7.3.8): tables and lists are data; equal cells, rows and items are ordinary up to a point.
# ----------------------------------------------------------------------------------------------------------
EQUAL_ENTRIES_THAT_ARE_DATA = {
    "a table row with three equal cells": (
        "Here is the comparison you asked for.\n\n| Feature | Basic | Plus | Pro |\n|---|---|---|---|\n"
        "| Offline mode | Not supported | Not supported | Not supported |\n| Sync | Every hour | Every minute | Live |"
    ),
    "a table row with eight equal cells": (
        "Opening days:\n\n| Shop | Mon | Tue | Wed | Thu | Fri | Sat | Sun | Hol |\n|---|---|---|---|---|---|---|---|---|\n"
        "| Main St | Open | Open | Open | Open | Open | Open | Open | Open |"
    ),
    "a table with three equal rows": (
        "Build log:\n\n| Step | Result |\n|---|---|\n| Unit tests | Passed cleanly |\n| Unit tests | Passed cleanly |\n"
        "| Unit tests | Passed cleanly |\n| Lint | Two warnings |"
    ),
    "a drawn table with equal cells": (
        "\u2502 Plan \u2502 Offline mode \u2502 Offline mode \u2502 Offline mode \u2502\n"
        "\u2502 Cost \u2502 Free of charge \u2502 Free of charge \u2502 Free of charge \u2502"
    ),
    "three equal list items": (
        "Status of the three mirrors:\n\n- Not reachable today\n- Not reachable today\n- Not reachable today\n\n"
        "I will try again tomorrow."
    ),
}


@pytest.mark.parametrize("name", list(EQUAL_ENTRIES_THAT_ARE_DATA))
def test_equal_entries_in_a_table_or_list_are_left_alone(name):
    answer = EQUAL_ENTRIES_THAT_ARE_DATA[name]
    guard = HLOG.run_pre_delivery_cjt_guard(user_text="Show me the overview", draft_reply=answer)
    assert guard["flags"] == [] and guard["final_reply"] == answer


RUNAWAYS_IN_DATA = {
    "one table row that never ends": ("| Day | " + " | ".join(["Not supported"] * 40) + " |", "| Day | Not supported |"),
    "the same table row thirty times": (
        "| Step | Result |\n|---|---|\n" + "| Unit tests | Passed cleanly |\n" * 30,
        "| Step | Result |\n|---|---|\n| Unit tests | Passed cleanly |",
    ),
    "the same list item six times": ("Status:\n\n" + "\n".join(["- Not reachable today"] * 6), "Status:\n\n- Not reachable today"),
    "a stutter inside one cell": (
        "| Note | I think that we should I think that we should I think that we should go |",
        "| Note | I think that we should go |",
    ),
    "a stutter inside one list item": (
        "- I think that we should I think that we should I think that we should go",
        "- I think that we should go",
    ),
}


@pytest.mark.parametrize("name", list(RUNAWAYS_IN_DATA))
def test_a_runaway_inside_a_table_or_list_is_still_caught_and_cleaned(name):
    answer, cleaned = RUNAWAYS_IN_DATA[name]
    guard = HLOG.run_pre_delivery_cjt_guard(user_text="Show me the overview", draft_reply=answer)
    assert "7.3.8:STUTTER_OR_LOOP_WHISPER" in guard["flags"]
    assert guard["final_reply"] == cleaned
