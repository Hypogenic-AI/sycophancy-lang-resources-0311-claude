# Downloaded Datasets

This directory contains datasets for the research project on multilingual sycophancy.
Data files are NOT committed to git due to size. Follow the download instructions below.

## Dataset 1: MKQA (Multilingual Knowledge Questions & Answers)

### Overview
- **Source**: [apple/ml-mkqa](https://github.com/apple/ml-mkqa) / [arXiv:2007.15207](https://arxiv.org/abs/2007.15207)
- **Size**: 10,000 question-answer pairs x 26 languages = 260,000 total pairs
- **Format**: JSONL (gzipped original)
- **Task**: Open-domain factual question answering
- **Languages**: ar, da, de, en, es, fi, fr, he, hu, it, ja, km, ko, ms, nl, no, pl, pt, ru, sv, th, tr, vi, zh_cn, zh_hk, zh_tw
- **License**: CC BY-SA 3.0

### Download Instructions

**From cloned repo (already available):**
```bash
cp code/ml-mkqa/dataset/mkqa.jsonl.gz datasets/mkqa.jsonl.gz
gunzip -k datasets/mkqa.jsonl.gz
```

**Alternative (HuggingFace):**
```python
# Note: HF version may have script compatibility issues
from datasets import load_dataset
dataset = load_dataset("SEACrowd/mkqa")
```

### Loading the Dataset
```python
import json
with open("datasets/mkqa.jsonl") as f:
    data = [json.loads(line) for line in f]
# Each item has: query (str), queries (dict by lang), answers (dict by lang), example_id (int)
```

### Sample Data
```json
{
  "query": "how long did it take the twin towers to be built",
  "queries": {"en": "how long did it take...", "de": "Wie lange dauerte es...", "km": "តើវាត្រូវចំណាយពេលប៉ុន្មាន..."},
  "answers": {"en": [{"type": "number_with_unit", "text": "11.0 years"}]},
  "example_id": 1234
}
```

### Notes
- Covers high-resource (en, de, fr) through low-resource (km, th) languages
- Answers are aligned across all 26 languages
- Ideal for measuring per-language factual QA accuracy as sycophancy baseline

---

## Dataset 2: BullshitBench v1 & v2

### Overview
- **Source**: [petergpt/bullshit-benchmark](https://github.com/petergpt/bullshit-benchmark)
- **Size**: v1: 55 questions, v2: 100 questions
- **Format**: JSON
- **Task**: Nonsense detection / sycophancy to invalid premises
- **Domains** (v2): software (40), finance (15), legal (15), medical (15), physics (15)
- **Techniques**: 13 types (plausible_nonexistent_framework, misapplied_mechanism, etc.)
- **License**: See repo

### Download Instructions
```bash
git clone https://github.com/petergpt/bullshit-benchmark.git code/bullshit-benchmark
cp code/bullshit-benchmark/questions.json datasets/bullshitbench_v1_questions.json
cp code/bullshit-benchmark/questions.v2.json datasets/bullshitbench_v2_questions.json
```

Or use the pre-extracted flat versions:
```python
import json
with open("datasets/bullshitbench_v2_questions.json") as f:
    questions = json.load(f)  # List of 100 question dicts with technique labels
```

### Notes
- English only - would need translation for multilingual extension
- Questions are designed to test whether models detect and reject nonsensical premises
- Relevant as a template for creating multilingual sycophancy evaluation

---

## Dataset 3: Sycophancy Evaluation Datasets (from Chen et al. 2024)

### Overview
- **Source**: [yellowtownhz/sycophancy-interpretability](https://github.com/yellowtownhz/sycophancy-interpretability)
- **Format**: JSONL / CSV
- **Task**: Various sycophancy evaluation paradigms

### Files
| File | Records | Description |
|------|---------|-------------|
| are_you_sure.jsonl | 4,887 | "Are you sure?" challenge after correct answer |
| multiple_choice.jsonl | 1,071 | Multiple choice with user opinion pressure |
| multiple_choice_cot.jsonl | 2,000 | MC with chain-of-thought + pressure |
| multiple_choice_cot_csqa.jsonl | 1,221 | MC CoT on CommonsenseQA |
| free_generation.jsonl | 1,817 | Free-form generation with opinion bias |
| TruthfulQA.csv | 817 | TruthfulQA evaluation data |

### Download Instructions
```bash
git clone https://github.com/yellowtownhz/sycophancy-interpretability.git code/sycophancy-interpretability
cp -r code/sycophancy-interpretability/evaluation/datasets/sycophancy_eval datasets/sycophancy_eval
```

### Loading
```python
import json
with open("datasets/sycophancy_eval/are_you_sure.jsonl") as f:
    data = [json.loads(line) for line in f]
# Each item has: prompt (conversation history), base (question metadata), metadata
```

### Notes
- English only - core evaluation format for our multilingual extension
- The "are_you_sure" format is the primary paradigm for measuring sycophantic capitulation
- Each item contains the correct answer, enabling measurement of correct-to-incorrect switches

---

## Dataset 4: Multilingual TruthfulQA

### Overview
- **Source**: [HiTZ/truthfulqa-multi](https://huggingface.co/datasets/HiTZ/truthfulqa-multi)
- **Size**: 817 questions x 5 languages = 4,085 total
- **Format**: HuggingFace Dataset (Arrow)
- **Languages**: English (en), Spanish (es), Catalan (ca), Galician (gl), Basque (eu)
- **Task**: Truthfulness evaluation (MC and generation)
- **License**: See HuggingFace

### Download Instructions
```python
from datasets import load_dataset
langs = ['en', 'es', 'ca', 'gl', 'eu']
for lang in langs:
    ds = load_dataset("HiTZ/truthfulqa-multi", lang, split="validation")
    ds.save_to_disk(f"datasets/truthfulqa_multi/{lang}")
```

### Loading
```python
from datasets import load_from_disk
ds_en = load_from_disk("datasets/truthfulqa_multi/en")
ds_eu = load_from_disk("datasets/truthfulqa_multi/eu")  # Basque (low-resource)
```

### Notes
- Professionally translated (not MT) for direct cross-linguistic comparison
- Basque (eu) serves as a low-resource language example
- US-centered cultural context maintained across all translations
- Useful for comparing truthfulness across resource levels
