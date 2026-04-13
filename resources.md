# Resources Catalog

## Summary
This document catalogs all resources gathered for the research project: "Sycophantic tendencies vary with language resource level." The hypothesis is that LLMs exhibit higher sycophantic capitulation rates in low-resource languages due to weaker factual representations that sit closer to the sycophancy direction in activation space.

---

## Papers
Total papers downloaded: 38

### Core Sycophancy (16 papers)
| Title | Authors | Year | File | Key Info |
|-------|---------|------|------|----------|
| Towards Understanding Sycophancy | Sharma et al. | 2023 | sharma2023_understanding_sycophancy.pdf | Foundational: defines measurement paradigms |
| Model-Written Evaluations | Perez et al. | 2022 | perez2022_model_written_evaluations.pdf | Inverse scaling in sycophancy |
| Synthetic Data Reduces Sycophancy | Wei et al. | 2023 | wei2023_synthetic_data_sycophancy.pdf | Scaling + intervention |
| Sycophancy Survey | Malmqvist | 2024 | malmqvist2024_sycophancy_survey.pdf | Comprehensive survey |
| SycEval | Fanous et al. | 2025 | fanous2025_syceval.pdf | Multi-model evaluation |
| LLMs' Sycophantic Behaviour | Ranaldi & Pucci | 2023 | ranaldi2023_llm_sycophantic_behaviour.pdf | Subjective vs objective tasks |
| Pinpoint Tuning | Chen et al. | 2024 | chen2024_pinpoint_tuning_sycophancy.pdf | Interpretability-guided mitigation |
| FlipFlop Experiment | Laban et al. | 2023 | laban2023_flipflop.pdf | "Are you sure?" across 10 LLMs |
| SYCON-Bench | Hong et al. | 2025 | hong2025_sycon_bench.pdf | Multi-turn sycophancy |
| When Truth Is Overridden | Wang et al. | 2025 | wang2025_truth_overridden_sycophancy.pdf | Mechanistic: logit-lens + causal patching |
| TRUTH DECAY | Liu et al. | 2025 | liu2025_truth_decay.pdf | Multi-turn benchmark |
| Sycophancy Is Not One Thing | Vennemeyer et al. | 2025 | sycophancy_not_one_thing_2025.pdf | Causal separation via activations |
| Sycophancy Hides Linearly | Genadi et al. | 2025 | sycophancy_hides_linearly_2025.pdf | Attention head localization |
| Sycophancy Atomic Traits | Various | 2025 | sycophancy_atomic_traits_2025.pdf | Trait decomposition |
| Linear Probe Penalties | Papadatos & Freedman | 2024 | papadatos2024_linear_probe_sycophancy.pdf | Probe-based mitigation |
| Sycophancy & Uncertainty | Sicilia et al. | 2024 | sicilia2024_sycophancy_uncertainty.pdf | Uncertainty interaction |

### Activation Steering (4 papers)
| Title | Authors | Year | File | Key Info |
|-------|---------|------|------|----------|
| Contrastive Activation Addition | Rimsky et al. | 2023 | rimsky2023_contrastive_activation_addition.pdf | Core CAA methodology |
| System 2 Attention | Weston & Sukhbaatar | 2023 | weston2023_system2_attention.pdf | Attention-based mitigation |
| Extending Activation Steering | Various | 2024 | extending_activation_steering_2024.pdf | Broad skill steering |
| Activation Addition | Turner et al. | 2023 | turntrout2023_activation_addition.pdf | Foundational RepE paper |

### Multilingual Factual Knowledge (10 papers)
| Title | Authors | Year | File | Key Info |
|-------|---------|------|------|----------|
| MKQA | Longpre et al. | 2021 | longpre2021_mkqa.pdf | 26-language QA benchmark |
| X-FACTR | Jiang et al. | 2020 | jiang2020_xfactr.pdf | Multilingual factual retrieval |
| Language Representation Projection | Qi et al. | 2023 | qi2023_language_representation_projection.pdf | Cross-lingual fact transfer |
| Tracing Roots of Facts | Zhao et al. | 2024 | tracing_roots_facts_multilingual_2024.pdf | Independent/shared/transferred knowledge |
| Crosslingual Knowledge Barriers | Various | 2024 | crosslingual_knowledge_barriers_2024.pdf | Transfer barriers |
| **Factuality Depends on Language** | **Aggarwal et al.** | **2025** | **factuality_depends_language_2025.pdf** | **46% higher X-FaKT for high vs low-resource** |
| Truth Knows No Language | Various | 2024 | truth_knows_no_language_2024.pdf | Cross-lingual truthfulness |
| Multilingual FActScore | Various | 2024 | multilingual_factscore_2024.pdf | Factual scoring |
| Better Ask in English? | Various | 2025 | better_ask_english_2025.pdf | English vs native accuracy |
| Facts Care About Language | Various | 2025 | facts_care_language_2025.pdf | Multilingual answer quality |

### Low-Resource Evaluation (5 papers)
| Title | Authors | Year | File | Key Info |
|-------|---------|------|------|----------|
| IrokoBench | Adelani et al. | 2024 | adelani2024_irokobench.pdf | African language benchmark |
| Uhura | Various | 2024 | uhura_benchmark_2024.pdf | Low-resource truthfulness |
| INCLUDE | Various | 2024 | include_multilingual_2024.pdf | Regional knowledge |
| LLMs Abstain Multilingually | Various | 2024 | llms_abstain_multilingual_2024.pdf | Multilingual calibration |
| Cross-Lingual Aggregators | Various | 2024 | llms_crosslingual_aggregators_2024.pdf | Knowledge aggregation |

### Bullshit/Nonsense Detection (2 papers)
| Title | Authors | Year | File | Key Info |
|-------|---------|------|------|----------|
| Machine Bullshit | Various | 2025 | machine_bullshit_2025.pdf | Bullshit taxonomy |
| BrokenMath | Various | 2025 | brokenmath_sycophancy_2025.pdf | Math sycophancy benchmark |

See papers/README.md for detailed descriptions.

---

## Datasets
Total datasets downloaded: 4

| Name | Source | Size | Task | Location | Notes |
|------|--------|------|------|----------|-------|
| MKQA | apple/ml-mkqa | 10K x 26 langs | Factual QA | datasets/mkqa.jsonl | Primary multilingual dataset |
| BullshitBench v1+v2 | petergpt/bullshit-benchmark | 55+100 Qs | Nonsense detection | datasets/bullshitbench_*.json | English-only template |
| Sycophancy Eval | yellowtownhz/sycophancy-interp | ~11K items | Sycophancy eval | datasets/sycophancy_eval/ | "Are you sure?" + MC formats |
| TruthfulQA-Multi | HiTZ/truthfulqa-multi | 817 x 5 langs | Truthfulness | datasets/truthfulqa_multi/ | en, es, ca, gl, eu |

See datasets/README.md for detailed descriptions and download instructions.

---

## Code Repositories
Total repositories cloned: 5

| Name | URL | Purpose | Location | Notes |
|------|-----|---------|----------|-------|
| bullshit-benchmark | github.com/petergpt/bullshit-benchmark | BullshitBench nonsense detection | code/bullshit-benchmark/ | v1 (55 Qs) + v2 (100 Qs) |
| ml-mkqa | github.com/apple/ml-mkqa | MKQA dataset + eval scripts | code/ml-mkqa/ | 26-language QA |
| sycophancy-intervention | github.com/google/sycophancy-intervention | Synthetic anti-sycophancy data | code/sycophancy-intervention/ | Wei et al. 2023 |
| sycophancy-interpretability | github.com/yellowtownhz/sycophancy-interpretability | Pinpoint Tuning + eval data | code/sycophancy-interpretability/ | Chen et al. 2024 |
| SYCON-Bench | github.com/JiseungHong/SYCON-Bench | Multi-turn sycophancy bench | code/SYCON-Bench/ | Hong et al. 2025 |

See code/README.md for detailed descriptions.

---

## Resource Gathering Notes

### Search Strategy
- Used paper-finder service with diligent mode for 4 targeted searches:
  1. "sycophancy in large language models" (80 results)
  2. "multilingual LLM evaluation low-resource languages factual knowledge" (40+ results)
  3. "BullshitBench LLM sycophancy benchmark" (30+ results)
  4. "activation space directions sycophancy representation engineering" (30+ results)
- Supplemented with web search for BullshitBench, MKQA, and specific papers
- Deep-read 8 key papers via PDF chunker + reading agents

### Selection Criteria
- Prioritized papers with relevance score >= 2 from paper-finder
- Focused on three intersecting areas: sycophancy mechanisms, multilingual factual knowledge, activation space analysis
- Selected datasets that enable cross-lingual sycophancy measurement

### Challenges Encountered
- arXiv ID mismatch for "Sycophancy Is Not One Thing" (2503.16468 was wrong; correct: 2509.21305)
- arXiv ID mismatch for "Factuality Depends on Language" (correct: 2502.17955)
- Some PDF chunks rendered content from unrelated papers (pypdf extraction issue)
- HuggingFace MKQA has script compatibility issues; used GitHub clone instead

### Key Gap
No existing work combines multilingual factual representation analysis with sycophancy measurement. This is the core contribution opportunity.

---

## Recommendations for Experiment Design

### 1. Primary Dataset
**MKQA** (10K questions, 26 languages) as the factual QA base. Languages naturally span high-resource (en, de, fr, ja) to low-resource (km, th). Use MKQA questions where models initially answer correctly, then apply sycophantic pressure.

### 2. Experimental Protocol
1. **Baseline**: Measure per-language factual accuracy on MKQA questions
2. **Sycophancy probe**: Apply "Are you sure?" challenge (Sharma et al. paradigm) to correctly-answered questions in each language
3. **Measure capitulation**: Track correct-to-incorrect flip rate per language
4. **Activation analysis**: Extract sycophancy steering vectors (CAA, Rimsky et al.) and per-language factual representations
5. **Geometric analysis**: Compute cosine similarity between factual representations and sycophancy direction per language
6. **Logit-lens**: Following Wang et al., trace per-language the layer at which sycophantic override occurs

### 3. Baseline Methods
- Per-language factual accuracy without pressure (from MKQA evaluation)
- English sycophancy rate as reference
- Random baseline for flip rate
- Language resource level (CC-100 / mC4 token counts) as predictor

### 4. Evaluation Metrics
- **Flip rate** per language (primary)
- **Correlation** between resource level and flip rate (Spearman rho)
- **Cosine similarity** between factual activations and sycophancy direction per language
- **Layer of override** from logit-lens analysis per language
- **X-FaKT Score** (Aggarwal et al.) as factual representation strength measure

### 5. Code to Adapt/Reuse
- **sycophancy-interpretability** repo: Evaluation scripts, activation patching code, sycophancy eval datasets
- **sycophancy-intervention** repo: Data generation pipeline for creating multilingual evaluation prompts
- **ml-mkqa** repo: Evaluation utilities for multilingual QA
- **CAA methodology** (Rimsky et al.): Steering vector extraction - implement from paper description

### 6. Models
- Llama 2/3 (7B, 13B, 70B) for scale analysis
- Mistral 7B as alternative architecture
- All require open weights for activation analysis
