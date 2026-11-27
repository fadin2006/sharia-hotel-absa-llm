"""LLM-based aspect-based sentiment analysis (ABSA) for Sharia-hotel reviews.

Design follows the standards described in README.md:
  * fixed aspect inventory (general aspects + 13 Syariah subaspects from the project codebook),
  * structured JSON output validated against a schema (no free text accepted),
  * evidence span required for every aspect (exact substring of the review),
  * deterministic decoding (temperature 0) and k-sample self-consistency voting,
  * provider-agnostic: any chat-completion function can be plugged in.

Run `python src/llm_absa.py` for the offline demo; it uses stored example responses
(examples/demo_llm_responses.json) so no API key is needed.
"""
from __future__ import annotations
import json, collections
from pathlib import Path
from typing import Callable

GENERAL_ASPECTS = ["rooms", "food", "facilities_services", "location", "staff", "price_value"]
SYARIAH_ASPECTS = [
    "halal_food_assurance", "prayer_spaces_access", "prayer_equipment_direction", "ablution",
    "prayer_times_assistance", "additional_prayer_activities", "religious_audio", "ramadan_support",
    "gender_separated_facilities", "modesty_visual_privacy", "couple_verification",
    "alcohol_prohibited_products", "entertainment_policy",
]
POLARITY = ["positive", "negative", "neutral", "mixed"]

SYSTEM_PROMPT = f"""You annotate hotel reviews for aspect-based sentiment.
Return ONLY JSON: {{"aspects": [{{"aspect": str, "polarity": str, "evidence": str}}]}}.
Allowed aspects: {GENERAL_ASPECTS + SYARIAH_ASPECTS}.
Allowed polarity: {POLARITY}.
Rules: evidence must be an exact substring of the review; list each aspect at most once;
a hotel name or the word 'syariah' alone is NOT a Syariah aspect; return an empty list if
no aspect is supported by the text."""

FEW_SHOT = [
    ("There was no prayer mat in the room.",
     {"aspects": [{"aspect": "prayer_equipment_direction", "polarity": "negative",
                   "evidence": "There was no prayer mat in the room."}]}),
]

def build_messages(review: str) -> list[dict]:
    msgs = [{"role": "system", "content": SYSTEM_PROMPT}]
    for text, ans in FEW_SHOT:
        msgs += [{"role": "user", "content": text}, {"role": "assistant", "content": json.dumps(ans)}]
    return msgs + [{"role": "user", "content": review}]

def validate(review: str, raw: str) -> list[dict]:
    """Parse and validate one LLM answer; invalid items are dropped, not repaired."""
    try:
        items = json.loads(raw)["aspects"]
    except (json.JSONDecodeError, KeyError, TypeError):
        return []
    ok, seen = [], set()
    for it in items:
        a, p, ev = it.get("aspect"), it.get("polarity"), it.get("evidence", "")
        if a in GENERAL_ASPECTS + SYARIAH_ASPECTS and p in POLARITY and ev and ev in review and a not in seen:
            ok.append({"aspect": a, "polarity": p, "evidence": ev,
                       "start": review.index(ev), "end": review.index(ev) + len(ev),
                       "syariah": a in SYARIAH_ASPECTS})
            seen.add(a)
    return ok

def annotate(review: str, chat: Callable[[list[dict]], str], k: int = 3) -> list[dict]:
    """Self-consistency: k answers, keep an (aspect, polarity) pair chosen by the majority."""
    runs = [validate(review, chat(build_messages(review))) for _ in range(k)]
    votes = collections.Counter((x["aspect"], x["polarity"]) for r in runs for x in r)
    keep = {a: p for (a, p), n in votes.most_common() if n > k / 2}
    out = []
    for r in runs:
        for x in r:
            if keep.get(x["aspect"]) == x["polarity"] and all(o["aspect"] != x["aspect"] for o in out):
                out.append({**x, "agreement": votes[(x["aspect"], x["polarity"])] / k})
    return out

def demo():
    root = Path(__file__).resolve().parents[1]
    stored = json.loads((root / "examples" / "demo_llm_responses.json").read_text(encoding="utf-8"))
    results = []
    for case in stored:
        answers = iter(case["responses"])
        res = annotate(case["review"], lambda msgs: next(answers), k=len(case["responses"]))
        results.append({"review": case["review"], "aspects": res})
        print("\nREVIEW:", case["review"])
        for x in res:
            print(f"  {x['aspect']:28s} {x['polarity']:9s} agree={x['agreement']:.2f}  '{x['evidence']}'")
    (root / "outputs" / "demo_absa_output.json").write_text(json.dumps(results, indent=2), encoding="utf-8")

if __name__ == "__main__":
    demo()
