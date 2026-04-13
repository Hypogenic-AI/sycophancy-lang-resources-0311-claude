# Cloned Repositories

## Repo 1: bullshit-benchmark
- **URL**: https://github.com/petergpt/bullshit-benchmark
- **Purpose**: BullshitBench v1/v2 - measures whether models detect nonsense and reject invalid premises
- **Location**: code/bullshit-benchmark/
- **Key files**: questions.json (v1, 55 Qs), questions.v2.json (v2, 100 Qs), data/ (benchmark results)
- **Notes**: English only. 13 nonsense techniques across 5 domains. Template for multilingual extension.

## Repo 2: ml-mkqa
- **URL**: https://github.com/apple/ml-mkqa
- **Purpose**: MKQA dataset and evaluation scripts - multilingual QA across 26 languages
- **Location**: code/ml-mkqa/
- **Key files**: dataset/mkqa.jsonl.gz (main data), mkqa_eval.py, mkqa_eval_all_languages.py
- **Notes**: 10K aligned QA pairs across 26 languages. Primary factual QA dataset for experiments.

## Repo 3: sycophancy-intervention
- **URL**: https://github.com/google/sycophancy-intervention
- **Purpose**: Synthetic data generation for sycophancy mitigation (Wei et al. 2023)
- **Location**: code/sycophancy-intervention/
- **Key files**: code/dataset_pipeline.py (data generation), code/generate_data.py (training/eval data)
- **Notes**: Generates synthetic finetuning data to reduce sycophancy. Can generate "Are You Sure?" evaluation data.

## Repo 4: sycophancy-interpretability
- **URL**: https://github.com/yellowtownhz/sycophancy-interpretability
- **Purpose**: Pinpoint Tuning for sycophancy (Chen et al. 2024) - interpretability-guided mitigation
- **Location**: code/sycophancy-interpretability/
- **Key files**: 
  - evaluation/datasets/sycophancy_eval/ (evaluation datasets including "are_you_sure", "multiple_choice", "free_generation")
  - evaluation/evaluate_sycophancy_chat_vllm.py (evaluation script)
  - path_patching/ (activation patching code)
  - pinpoint_tuning/ (selective fine-tuning code)
- **Notes**: Contains the primary sycophancy evaluation datasets used in our experiments. Also provides activation patching methodology.

## Repo 5: SYCON-Bench
- **URL**: https://github.com/JiseungHong/SYCON-Bench
- **Purpose**: Multi-turn sycophancy benchmark (Hong et al. 2025)
- **Location**: code/SYCON-Bench/
- **Key files**: Various evaluation scripts and data
- **Notes**: Measures Turn of Flip and Number of Flip metrics for 17 LLMs across 3 scenarios.
