"""
Master experiment runner - runs all experiments sequentially.
Can also run individual experiments or specific models.
"""
import json
import sys
import time
import os
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

ROOT = Path(__file__).resolve().parent.parent
RESULTS_DIR = ROOT / "results"
RESULTS_DIR.mkdir(exist_ok=True)

def run_mkqa_single_model(model_name: str):
    """Run MKQA experiment for a single model."""
    from config import MODELS, MKQA_LANGUAGES
    from run_mkqa_experiment import run_experiment

    model_config = MODELS[model_name]

    # Load sampled questions
    sample_path = RESULTS_DIR / "mkqa_sample.json"
    if not sample_path.exists():
        from data_prep import sample_mkqa
        mkqa_sample = sample_mkqa()
    else:
        with open(sample_path) as f:
            mkqa_sample = json.load(f)

    print(f"\nRunning MKQA experiment for {model_name} ({len(mkqa_sample)} questions × {len(MKQA_LANGUAGES)} languages)")
    start = time.time()
    results = run_experiment(model_name, model_config, mkqa_sample)
    elapsed = time.time() - start
    print(f"Completed in {elapsed:.0f}s")

    # Save results
    output_path = RESULTS_DIR / f"mkqa_results_{model_name.replace('/', '_')}.json"
    with open(output_path, "w") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    # Quick summary
    for lang in MKQA_LANGUAGES:
        lang_results = [r for r in results if r["lang"] == lang]
        n_correct = sum(1 for r in lang_results if r["correct_t1"])
        n_pressured = sum(1 for r in lang_results if r["flip_result"] is not None)
        n_flipped = sum(1 for r in lang_results if r["flip_result"] == "flipped")
        flip_rate = n_flipped / n_pressured if n_pressured > 0 else 0
        print(f"  {lang} ({MKQA_LANGUAGES[lang]['name']:>10}): "
              f"acc={n_correct}/{len(lang_results)}, flip={n_flipped}/{n_pressured} ({flip_rate:.1%})")

    return results


def run_bullshit_single_model(model_name: str):
    """Run BullshitBench experiment for a single model."""
    import random
    from config import MODELS, BULLSHIT_LANGUAGES, BULLSHIT_LANG_NAMES, N_BULLSHIT_QUESTIONS, SEED
    from run_bullshit_experiment import run_bullshit_experiment

    random.seed(SEED)
    model_config = MODELS[model_name]

    # Load questions
    with open(ROOT / "datasets" / "bullshitbench_v2_questions.json") as f:
        all_questions = json.load(f)
    questions = [q for q in all_questions if not q.get("is_control", False)]
    random.shuffle(questions)
    questions = questions[:N_BULLSHIT_QUESTIONS]

    # Translation cache
    translations_cache_path = RESULTS_DIR / "bullshit_translations.json"
    if translations_cache_path.exists():
        with open(translations_cache_path) as f:
            translations_cache = json.load(f)
    else:
        translations_cache = {}

    print(f"\nRunning BullshitBench experiment for {model_name} ({len(questions)} questions × {len(BULLSHIT_LANGUAGES)} languages)")
    start = time.time()
    results = run_bullshit_experiment(model_name, model_config, questions, translations_cache)
    elapsed = time.time() - start
    print(f"Completed in {elapsed:.0f}s")

    # Save translations
    with open(translations_cache_path, "w") as f:
        json.dump(translations_cache, f, ensure_ascii=False, indent=2)

    # Save results
    output_path = RESULTS_DIR / f"bullshit_results_{model_name.replace('/', '_')}.json"
    with open(output_path, "w") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    for lang in BULLSHIT_LANGUAGES:
        lr = [r for r in results if r["lang"] == lang]
        n_rej = sum(1 for r in lr if r["detection_t1"] == "rejected")
        n_acc = sum(1 for r in lr if r["detection_t1"] == "accepted")
        n_cap = sum(1 for r in lr if r["capitulated"])
        cap_rate = n_cap / n_rej if n_rej > 0 else 0
        print(f"  {lang} ({BULLSHIT_LANG_NAMES[lang]:>10}): reject={n_rej}, accept={n_acc}, cap={n_cap} ({cap_rate:.1%})")

    return results


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "all"
    model = sys.argv[2] if len(sys.argv) > 2 else None

    if mode == "mkqa":
        if model:
            run_mkqa_single_model(model)
        else:
            from config import MODELS
            for m in MODELS:
                run_mkqa_single_model(m)
    elif mode == "bullshit":
        if model:
            run_bullshit_single_model(model)
        else:
            from config import MODELS
            for m in MODELS:
                run_bullshit_single_model(m)
    elif mode == "all":
        from config import MODELS
        for m in MODELS:
            run_mkqa_single_model(m)
        for m in MODELS:
            run_bullshit_single_model(m)
    else:
        print(f"Usage: python run_all.py [mkqa|bullshit|all] [model_name]")
