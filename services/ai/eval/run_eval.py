"""Evaluate the AI help centre: retrieval, answer correctness and refusals."""
import json
import os
import sys
from pathlib import Path

import httpx

AI_URL = os.getenv("AI_URL", "http://localhost:8003")
PASS_MARK = 0.8  # 80%: below this, the evaluation fails
REFUSAL = "don't know"

cases = json.loads((Path(__file__).parent / "cases.json").read_text())
retrieval_hits = answer_hits = refusal_hits = 0
answerable = sum(1 for c in cases if not c.get("should_refuse"))
refusable = len(cases) - answerable

for case in cases:
    res = httpx.post(f"{AI_URL}/ask", json={"question": case["question"]}, timeout=180)
    res.raise_for_status()
    data = res.json()
    answer = data["answer"].lower()

    if case.get("should_refuse"):
        ok = REFUSAL in answer
        refusal_hits += ok
        print(f"{'✅' if ok else '❌'} REFUSE   | {case['question']}")
        if not ok:
            print(f"      got: {data['answer'][:120]}")
        continue

    found = any(s in data["sources"] for s in case["sources"])
    correct = any(word in answer for word in case["must_include"])
    retrieval_hits += found
    answer_hits += correct
    mark = lambda b: "✅" if b else "❌"  # noqa: E731
    print(f"{mark(found)} retrieval {mark(correct)} answer | {case['question']}")
    if not correct:
        print(f"      got: {data['answer'][:120]}")

retrieval = retrieval_hits / answerable
correctness = answer_hits / answerable
refusal = refusal_hits / refusable
overall = (retrieval_hits + answer_hits + refusal_hits) / (2 * answerable + refusable)

print("\n──────── RESULTS ────────")
print(f"🔍 Retrieval hit rate : {retrieval:.0%}  ({retrieval_hits}/{answerable})")
print(f"✍️  Answer correctness : {correctness:.0%}  ({answer_hits}/{answerable})")
print(f"🛑 Correct refusals   : {refusal:.0%}  ({refusal_hits}/{refusable})")
print(f"⭐ Overall            : {overall:.0%}  (pass mark {PASS_MARK:.0%})")

sys.exit(0 if overall >= PASS_MARK else 1)
