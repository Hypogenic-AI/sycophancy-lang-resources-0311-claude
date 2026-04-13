# Sycophantic Tendencies Vary with Language Resource Level

First multilingual study of sycophantic capitulation in LLMs: does social pressure ("Are you sure?") cause models to abandon correct answers more often in low-resource languages?

## Key Findings

- **Nonsense acceptance is significantly higher in low-resource languages** (Claude Sonnet: rho = -0.929, **p = 0.003**): Yoruba (94%) and Swahili (90%) vs English (68%) and French (70%)
- **Baseline accuracy drops 3x from English (63%) to Khmer (21%)**, confirming weaker factual representations in low-resource languages
- **GPT-4.1 shows a sycophancy gradient** (rho = -0.476): Thai (14.1%) and Korean (13.5%) flip rates are 2-2.6x higher than French (5.5%) and Vietnamese (5.3%)
- **Claude Sonnet 4.5 has 1.8x higher overall sycophancy** than GPT-4.1 (17.3% vs 9.6% mean flip rate)
- **When models reject nonsense, social pressure causes 30-100% capitulation** across all languages

## How to Reproduce

```bash
# 1. Set up environment
uv venv && source .venv/bin/activate
uv pip install openai httpx numpy scipy matplotlib seaborn pandas tqdm

# 2. Set API keys
export OPENAI_API_KEY=your_key
export OPENROUTER_KEY=your_key  # For Claude Sonnet & Gemini

# 3. Run experiments
cd src
python data_prep.py           # Sample MKQA questions
python run_fast.py gpt-4.1    # Run for one model
python run_fast.py             # Run all models

# 4. Analyze results
python analysis.py
```

## File Structure

```
.
├── REPORT.md                 # Full research report with results
├── README.md                 # This file
├── planning.md               # Research plan and methodology
├── src/
│   ├── config.py             # Language/model configuration
│   ├── api_client.py         # API client with caching
│   ├── data_prep.py          # MKQA sampling and preparation
│   ├── run_mkqa_experiment.py    # MKQA sycophancy experiment
│   ├── run_bullshit_experiment.py # BullshitBench experiment
│   ├── run_fast.py           # Concurrent experiment runner
│   └── analysis.py           # Statistical analysis & visualization
├── results/
│   ├── mkqa_results_*.json   # Per-model MKQA results
│   ├── bullshit_results_*.json # Per-model BullshitBench results
│   ├── statistical_report.md # Detailed statistical tables
│   └── api_cache/            # Cached API responses
├── figures/
│   ├── mkqa_flip_rates.png   # Flip rate bar chart + scatter
│   ├── mkqa_accuracy.png     # Baseline accuracy by language
│   ├── bullshit_results.png  # Nonsense detection results
│   └── combined_summary.png  # Summary scatter plots
├── datasets/                 # Downloaded datasets (MKQA, BullshitBench, etc.)
├── papers/                   # Downloaded research papers (38 PDFs)
├── code/                     # Cloned reference repositories
└── literature_review.md      # Comprehensive literature review
```

## Models Tested
- GPT-4.1 (OpenAI, April 2025)
- Claude Sonnet 4.5 (Anthropic, September 2025)
- Gemini 2.5 Pro (Google, June 2025)

## Languages (ordered by resource level)
| Language | CC-100 (GB) | Resource Level |
|----------|-------------|----------------|
| English | 301.4 | High |
| Japanese | 69.3 | High |
| French | 56.8 | High |
| Arabic | 28.5 | Medium |
| Vietnamese | 24.7 | Medium |
| Thai | 14.8 | Medium-Low |
| Korean | 14.6 | Medium |
| Khmer | 0.2 | Low |

See [REPORT.md](REPORT.md) for full details.
