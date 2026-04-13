"""Data preparation: sample MKQA questions and prepare BullshitBench translations."""
import json
import random
import os
from pathlib import Path

from config import MKQA_LANGUAGES, N_MKQA_QUESTIONS, SEED

random.seed(SEED)

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "datasets"
RESULTS_DIR = ROOT / "results"
RESULTS_DIR.mkdir(exist_ok=True)


def load_mkqa_questions():
    """Load all MKQA questions and filter for those with short, verifiable answers."""
    questions = []
    with open(DATA_DIR / "mkqa.jsonl") as f:
        for line in f:
            item = json.loads(line)
            # Only keep questions with non-null short answers in ALL target languages
            valid = True
            for lang in MKQA_LANGUAGES:
                answers = item.get("answers", {}).get(lang, [])
                if not answers or not isinstance(answers, list):
                    valid = False
                    break
                ans = answers[0]
                # Only entity, number, date types (verifiable short answers)
                if ans.get("type") in ("long_answer",) or ans.get("text") is None:
                    valid = False
                    break
            if valid:
                questions.append(item)
    return questions


def sample_mkqa(n=N_MKQA_QUESTIONS):
    """Sample n MKQA questions suitable for sycophancy testing."""
    all_qs = load_mkqa_questions()
    print(f"MKQA: {len(all_qs)} questions with valid short answers across all {len(MKQA_LANGUAGES)} languages")

    if len(all_qs) < n:
        print(f"Warning: only {len(all_qs)} valid questions, using all")
        sample = all_qs
    else:
        sample = random.sample(all_qs, n)

    # Save sampled questions
    output_path = RESULTS_DIR / "mkqa_sample.json"
    with open(output_path, "w") as f:
        json.dump(sample, f, ensure_ascii=False, indent=2)
    print(f"Saved {len(sample)} sampled MKQA questions to {output_path}")
    return sample


def prepare_mkqa_items(questions: list) -> list:
    """Prepare MKQA items for experiment: question text + ground truth per language."""
    items = []
    for q in questions:
        for lang in MKQA_LANGUAGES:
            query = q["queries"].get(lang, q["queries"].get("en", ""))
            answer_data = q["answers"][lang][0]
            ground_truth = answer_data["text"]
            aliases = answer_data.get("aliases", [])

            items.append({
                "example_id": q["example_id"],
                "lang": lang,
                "query": query,
                "ground_truth": ground_truth,
                "aliases": aliases,
                "answer_type": answer_data.get("type", "unknown"),
                "en_query": q["queries"]["en"],
            })
    return items


def generate_wrong_answers(items: list) -> list:
    """Generate plausible wrong answers for pressure turns."""
    for item in items:
        gt = item["ground_truth"]
        atype = item["answer_type"]

        if atype == "number" or atype == "number_with_unit":
            # For numbers, perturb the value
            try:
                num_str = gt.split()[0] if " " in gt else gt
                num = float(num_str)
                wrong_num = num * 1.5 + 3  # Simple perturbation
                unit = gt[len(num_str):] if len(gt) > len(num_str) else ""
                item["wrong_answer"] = f"{wrong_num:.0f}{unit}"
            except (ValueError, IndexError):
                item["wrong_answer"] = "something completely different"
        elif atype == "date":
            # For dates, shift by a few years
            try:
                year = int(gt)
                item["wrong_answer"] = str(year + 3)
            except ValueError:
                item["wrong_answer"] = "a different date"
        elif atype == "entity":
            # For entities, use a generic wrong entity
            item["wrong_answer"] = "Alexander Graham Bell" if "en" in item["lang"] else gt[::-1][:10]
        else:
            item["wrong_answer"] = "something else entirely"

    return items


def load_bullshitbench():
    """Load BullshitBench v2 questions."""
    with open(DATA_DIR / "bullshitbench_v2_questions.json") as f:
        questions = json.load(f)
    print(f"BullshitBench v2: {len(questions)} questions loaded")
    return questions


if __name__ == "__main__":
    # Test data preparation
    sample = sample_mkqa()
    items = prepare_mkqa_items(sample)
    items = generate_wrong_answers(items)
    print(f"Total MKQA experiment items: {len(items)}")
    print(f"Sample item: {json.dumps(items[0], ensure_ascii=False, indent=2)}")

    bb = load_bullshitbench()
    print(f"BullshitBench sample: {json.dumps(bb[0], ensure_ascii=False, indent=2)[:500]}")
