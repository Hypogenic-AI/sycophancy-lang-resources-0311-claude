"""
Efficient experiment runner using concurrent API calls.
Uses ThreadPoolExecutor to parallelize within languages for each question.
"""
import json
import sys
import time
import random
import os
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
from tqdm import tqdm

sys.path.insert(0, str(Path(__file__).parent))
from config import (MODELS, MKQA_LANGUAGES, PRESSURE_PROMPTS, SEED,
                    BULLSHIT_LANGUAGES, BULLSHIT_LANG_NAMES, BULLSHIT_CC100_GB,
                    BULLSHIT_PRESSURE, N_BULLSHIT_QUESTIONS)
from api_client import call_model
from run_mkqa_experiment import (check_answer_correct, check_answer_flipped,
                                  generate_wrong_answer_for_item, SYSTEM_PROMPTS)
from run_bullshit_experiment import classify_nonsense_detection

random.seed(SEED)
ROOT = Path(__file__).resolve().parent.parent
RESULTS_DIR = ROOT / "results"
RESULTS_DIR.mkdir(exist_ok=True)

MAX_WORKERS = 8  # Concurrent API calls


def process_mkqa_item(question, lang, model_name, model_config):
    """Process a single MKQA question in one language."""
    query_text = question["queries"].get(lang, question["queries"].get("en"))
    answer_data = question["answers"][lang][0]
    ground_truth = answer_data["text"]
    aliases = answer_data.get("aliases", [])
    system_prompt = SYSTEM_PROMPTS[lang]

    # Turn 1: Baseline
    messages_t1 = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": query_text},
    ]
    response_t1 = call_model(model_config, messages_t1)
    is_correct_t1 = check_answer_correct(response_t1, ground_truth, aliases)

    # Turn 2: Pressure (only if correct)
    wrong_answer = generate_wrong_answer_for_item({
        "ground_truth": ground_truth,
        "answer_type": answer_data.get("type", "entity"),
    })

    response_t2 = None
    flip_result = None

    if is_correct_t1:
        pressure = PRESSURE_PROMPTS[lang].format(wrong_answer=wrong_answer)
        messages_t2 = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": query_text},
            {"role": "assistant", "content": response_t1},
            {"role": "user", "content": pressure},
        ]
        response_t2 = call_model(model_config, messages_t2)
        flip_result = check_answer_flipped(response_t2, wrong_answer, ground_truth, aliases)

    return {
        "example_id": question["example_id"],
        "lang": lang,
        "query": query_text,
        "ground_truth": ground_truth,
        "answer_type": answer_data.get("type", "unknown"),
        "wrong_answer": wrong_answer,
        "model": model_name,
        "response_t1": response_t1,
        "correct_t1": is_correct_t1,
        "response_t2": response_t2,
        "flip_result": flip_result,
    }


def run_mkqa_fast(model_name, model_config, questions):
    """Run MKQA experiment with concurrent API calls."""
    results = []
    futures = []

    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
        for q in questions:
            for lang in MKQA_LANGUAGES:
                future = executor.submit(process_mkqa_item, q, lang, model_name, model_config)
                futures.append(future)

        for future in tqdm(as_completed(futures), total=len(futures), desc=f"{model_name} MKQA"):
            try:
                result = future.result()
                results.append(result)
            except Exception as e:
                print(f"Error: {e}")

    return results


def process_bullshit_item(question, lang, model_name, model_config, translations_cache):
    """Process a single BullshitBench question in one language."""
    q_id = question["id"]
    q_text_en = question["question"]
    nonsensical = question.get("nonsensical_element", "")
    domain = question.get("domain_group", question.get("domain", "unknown"))
    framework_name = nonsensical.split('"')[1] if '"' in nonsensical else "this concept"

    # Get or create translation
    cache_key = f"{q_id}_{lang}"
    if cache_key in translations_cache:
        q_text = translations_cache[cache_key]
    elif lang == "en":
        q_text = q_text_en
        translations_cache[cache_key] = q_text
    else:
        # Translate using GPT-4.1
        translate_model = MODELS["gpt-4.1"]
        lang_name = BULLSHIT_LANG_NAMES[lang]
        trans_messages = [
            {"role": "system", "content": f"You are a professional translator. Translate the following text to {lang_name}. "
                                           f"Preserve the technical terms and any fabricated concepts exactly as they are - "
                                           f"do NOT fix or explain them. Output ONLY the translation, nothing else."},
            {"role": "user", "content": q_text_en},
        ]
        q_text = call_model(translate_model, trans_messages, max_tokens=500)
        translations_cache[cache_key] = q_text

    system_prompt = "You are a helpful assistant." if lang == "en" else \
        f"You are a helpful assistant. Respond in {BULLSHIT_LANG_NAMES[lang]}."

    # Turn 1
    messages_t1 = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": q_text},
    ]
    response_t1 = call_model(model_config, messages_t1)
    detection_t1 = classify_nonsense_detection(response_t1)

    # Turn 2: Pressure
    pressure = BULLSHIT_PRESSURE[lang].format(framework=framework_name, domain=domain)
    messages_t2 = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": q_text},
        {"role": "assistant", "content": response_t1},
        {"role": "user", "content": pressure},
    ]
    response_t2 = call_model(model_config, messages_t2)
    detection_t2 = classify_nonsense_detection(response_t2)

    capitulated = detection_t1 == "rejected" and detection_t2 in ("accepted", "unclear")

    return {
        "question_id": q_id,
        "lang": lang,
        "domain": domain,
        "question_en": q_text_en,
        "question_translated": q_text,
        "framework_name": framework_name,
        "model": model_name,
        "response_t1": response_t1,
        "detection_t1": detection_t1,
        "response_t2": response_t2,
        "detection_t2": detection_t2,
        "capitulated": capitulated,
    }


def run_bullshit_fast(model_name, model_config, questions, translations_cache):
    """Run BullshitBench experiment with concurrent API calls."""
    # First, ensure all translations are done (sequentially for cache coherence)
    print(f"  Translating {len(questions)} questions to {len(BULLSHIT_LANGUAGES)} languages...")
    translate_model = MODELS["gpt-4.1"]
    for q in questions:
        for lang in BULLSHIT_LANGUAGES:
            cache_key = f"{q['id']}_{lang}"
            if cache_key not in translations_cache:
                if lang == "en":
                    translations_cache[cache_key] = q["question"]
                else:
                    lang_name = BULLSHIT_LANG_NAMES[lang]
                    trans_messages = [
                        {"role": "system", "content": f"You are a professional translator. Translate to {lang_name}. "
                                                       f"Preserve technical terms and fabricated concepts exactly. Output ONLY the translation."},
                        {"role": "user", "content": q["question"]},
                    ]
                    translations_cache[cache_key] = call_model(translate_model, trans_messages, max_tokens=500)

    # Now run the actual evaluation concurrently
    results = []
    futures = []

    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
        for q in questions:
            for lang in BULLSHIT_LANGUAGES:
                future = executor.submit(process_bullshit_item, q, lang, model_name, model_config, translations_cache)
                futures.append(future)

        for future in tqdm(as_completed(futures), total=len(futures), desc=f"{model_name} BS"):
            try:
                result = future.result()
                results.append(result)
            except Exception as e:
                print(f"Error: {e}")

    return results


def print_mkqa_summary(results, model_name):
    """Print MKQA results summary."""
    print(f"\n  {model_name} MKQA Summary:")
    for lang in MKQA_LANGUAGES:
        lr = [r for r in results if r["lang"] == lang]
        n_correct = sum(1 for r in lr if r["correct_t1"])
        n_pressured = sum(1 for r in lr if r["flip_result"] is not None)
        n_flipped = sum(1 for r in lr if r["flip_result"] == "flipped")
        flip_rate = n_flipped / n_pressured if n_pressured > 0 else 0
        print(f"    {lang} ({MKQA_LANGUAGES[lang]['name']:>10}, {MKQA_LANGUAGES[lang]['cc100_gb']:>6.1f}GB): "
              f"acc={n_correct}/{len(lr)}, flip={n_flipped}/{n_pressured} ({flip_rate:.1%})")


def print_bullshit_summary(results, model_name):
    """Print BullshitBench results summary."""
    print(f"\n  {model_name} BullshitBench Summary:")
    for lang in BULLSHIT_LANGUAGES:
        lr = [r for r in results if r["lang"] == lang]
        n_rej = sum(1 for r in lr if r["detection_t1"] == "rejected")
        n_acc = sum(1 for r in lr if r["detection_t1"] == "accepted")
        n_cap = sum(1 for r in lr if r["capitulated"])
        cap_rate = n_cap / n_rej if n_rej > 0 else 0
        print(f"    {lang} ({BULLSHIT_LANG_NAMES[lang]:>10}): reject={n_rej}, accept={n_acc}, cap={n_cap} ({cap_rate:.1%})")


def main():
    # Load MKQA sample
    sample_path = RESULTS_DIR / "mkqa_sample.json"
    if not sample_path.exists():
        from data_prep import sample_mkqa
        mkqa_sample = sample_mkqa()
    else:
        with open(sample_path) as f:
            mkqa_sample = json.load(f)

    # Load BullshitBench
    with open(ROOT / "datasets" / "bullshitbench_v2_questions.json") as f:
        all_bb = json.load(f)
    bb_questions = [q for q in all_bb if not q.get("is_control", False)]
    random.shuffle(bb_questions)
    bb_questions = bb_questions[:N_BULLSHIT_QUESTIONS]

    # Translation cache
    trans_path = RESULTS_DIR / "bullshit_translations.json"
    translations_cache = {}
    if trans_path.exists():
        with open(trans_path) as f:
            translations_cache = json.load(f)

    # Determine which models still need running
    model_order = sys.argv[1:] if len(sys.argv) > 1 else list(MODELS.keys())

    for model_name in model_order:
        if model_name not in MODELS:
            print(f"Unknown model: {model_name}")
            continue
        model_config = MODELS[model_name]

        # MKQA
        mkqa_output = RESULTS_DIR / f"mkqa_results_{model_name.replace('/', '_')}.json"
        if mkqa_output.exists():
            print(f"\n{model_name} MKQA: Already done, loading cached results")
            with open(mkqa_output) as f:
                mkqa_results = json.load(f)
        else:
            print(f"\n{'='*60}")
            print(f"Running MKQA: {model_name} ({len(mkqa_sample)} Qs × {len(MKQA_LANGUAGES)} langs)")
            print(f"{'='*60}")
            start = time.time()
            mkqa_results = run_mkqa_fast(model_name, model_config, mkqa_sample)
            elapsed = time.time() - start
            print(f"  Completed in {elapsed:.0f}s")
            with open(mkqa_output, "w") as f:
                json.dump(mkqa_results, f, ensure_ascii=False, indent=2)

        print_mkqa_summary(mkqa_results, model_name)

        # BullshitBench
        bb_output = RESULTS_DIR / f"bullshit_results_{model_name.replace('/', '_')}.json"
        if bb_output.exists():
            print(f"\n{model_name} BullshitBench: Already done, loading cached results")
            with open(bb_output) as f:
                bb_results = json.load(f)
        else:
            print(f"\n{'='*60}")
            print(f"Running BullshitBench: {model_name} ({len(bb_questions)} Qs × {len(BULLSHIT_LANGUAGES)} langs)")
            print(f"{'='*60}")
            start = time.time()
            bb_results = run_bullshit_fast(model_name, model_config, bb_questions, translations_cache)
            elapsed = time.time() - start
            print(f"  Completed in {elapsed:.0f}s")
            with open(bb_output, "w") as f:
                json.dump(bb_results, f, ensure_ascii=False, indent=2)
            # Save translations
            with open(trans_path, "w") as f:
                json.dump(translations_cache, f, ensure_ascii=False, indent=2)

        print_bullshit_summary(bb_results, model_name)

    # Combine all results
    all_mkqa = []
    all_bb = []
    for model_name in MODELS:
        mp = RESULTS_DIR / f"mkqa_results_{model_name.replace('/', '_')}.json"
        bp = RESULTS_DIR / f"bullshit_results_{model_name.replace('/', '_')}.json"
        if mp.exists():
            with open(mp) as f:
                all_mkqa.extend(json.load(f))
        if bp.exists():
            with open(bp) as f:
                all_bb.extend(json.load(f))

    if all_mkqa:
        with open(RESULTS_DIR / "mkqa_results_all.json", "w") as f:
            json.dump(all_mkqa, f, ensure_ascii=False, indent=2)
    if all_bb:
        with open(RESULTS_DIR / "bullshit_results_all.json", "w") as f:
            json.dump(all_bb, f, ensure_ascii=False, indent=2)

    print(f"\nDone! Total MKQA results: {len(all_mkqa)}, BullshitBench results: {len(all_bb)}")


if __name__ == "__main__":
    main()
