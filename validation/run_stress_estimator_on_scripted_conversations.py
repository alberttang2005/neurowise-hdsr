import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from neurowise.stress_estimator import StressEstimator


def load_conversations(path):
    with open(path) as f:
        return json.load(f)["conversations"]


def process_conversation(conversation):
    estimator = StressEstimator()
    rows = []
    turn_number = 0

    for turn in conversation["turns"]:
        if turn["speaker"] != "user":
            continue
        turn_number += 1
        score, rationale, categories = estimator.calculate_stress(turn["message"])
        rows.append({
            "conversation_id": conversation["conversation_id"],
            "expected_category": conversation["expected_category"],
            "turn_number": turn_number,
            "algorithm_stress_score": round(score, 3),
            "algorithm_categories": ",".join(categories),
            "algorithm_rationale": rationale,
        })
    return rows


def main():
    here = Path(__file__).resolve().parent
    conversations = load_conversations(here / "sample_conversations.json")
    rows = []
    for conversation in conversations:
        rows.extend(process_conversation(conversation))

    out = here / "algorithm_scores_generated.csv"
    with open(out, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    print(f"Wrote {len(rows)} scripted-turn scores to {out}")


if __name__ == "__main__":
    main()

