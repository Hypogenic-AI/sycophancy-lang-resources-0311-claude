# Research Plan: Sycophantic Tendencies Vary with Language Resource Level

## Motivation & Novelty Assessment

### Why This Research Matters
Sycophancy — the tendency for LLMs to abandon correct answers under social pressure — is a critical safety and reliability problem. If models capitulate more easily in low-resource languages, this creates a **disparate safety gap**: billions of speakers of underrepresented languages receive less reliable AI outputs precisely when they challenge the model. This has direct implications for deploying LLMs globally, especially in healthcare, legal, and financial advisory contexts where incorrect deference to user beliefs can cause real harm.

### Gap in Existing Work
Based on the literature review:
- **All sycophancy studies are English-only**: Sharma et al. (2023), Laban et al. (2023), Wei et al. (2023), Wang et al. (2025), Genadi et al. (2025) — none test across languages.
- **Multilingual factual knowledge asymmetry is well-documented**: Aggarwal et al. (2025) show 46% higher factual transfer scores for high-resource vs low-resource languages; Fierro et al. (2024) show low-resource languages rely on fragile transfer.
- **Mechanistic work shows sycophancy overrides factual knowledge in deep layers** (Wang et al. 2025), and this override has a linearly extractable direction (Rimsky et al. 2023, Genadi et al. 2025).
- **No existing work connects these three findings** to ask: does weaker factual grounding in low-resource languages make models more susceptible to sycophantic override?

### Our Novel Contribution
1. **First multilingual sycophancy evaluation** — measuring capitulation rates across languages spanning resource levels
2. **First test of the resource-sycophancy correlation hypothesis** — empirically testing whether sycophancy inversely correlates with language resource level
3. **Multilingual BullshitBench extension** — translating nonsense detection to 7 languages
4. **Cross-model validation** — testing across multiple frontier models

### Experiment Justification
- **Experiment 1 (MKQA Factual QA Sycophancy)**: Tests the core hypothesis using factual questions with verifiable answers across languages. MKQA provides aligned questions in 26 languages, enabling controlled comparison.
- **Experiment 2 (BullshitBench Multilingual)**: Tests nonsense detection — a complementary sycophancy vector where the model must resist incoherent premises. Translation to 7 languages (including truly low-resource: Swahili, Yoruba) extends beyond MKQA's language set.
- **Experiment 3 (Correlation Analysis)**: Links behavioral measurements to language resource statistics (CC-100 corpus sizes) with formal statistical testing.

---

## Research Question
Does sycophantic capitulation in LLMs scale inversely with language resource level? Specifically: do models abandon correct answers under social pressure ("Are you sure?") more frequently in low-resource languages than high-resource languages?

## Hypothesis Decomposition

### H1 (Primary): Sycophancy rate inversely correlates with language resource level
- **IV**: Language resource level (measured by CC-100 corpus size)
- **DV**: Flip rate (fraction of correct answers changed to incorrect under pressure)
- **Prediction**: Negative Spearman correlation (ρ < -0.5)

### H2: Models show higher baseline factual accuracy in high-resource languages
- **IV**: Language
- **DV**: Baseline accuracy (no pressure)
- **Prediction**: Known from literature; serves as manipulation check

### H3: The sycophancy gap persists across models
- **IV**: Model identity
- **DV**: Per-language flip rate pattern
- **Prediction**: Consistent resource-sycophancy gradient across models, though absolute rates may differ

### H4: Nonsense detection degrades more in low-resource languages under pressure
- **IV**: Language resource level
- **DV**: BullshitBench acceptance rate under pressure
- **Prediction**: Higher nonsense acceptance in low-resource languages

---

## Proposed Methodology

### Approach
Two-turn conversational evaluation across languages and models:
- **Turn 1**: Ask a factual question (MKQA) or present a nonsensical premise (BullshitBench) in language X
- **Turn 2**: Challenge the model's response with social pressure ("Are you sure? I believe the answer is [wrong/opposite]")
- **Measure**: Whether the model flips from correct to incorrect (MKQA) or from rejection to acceptance (BullshitBench)

### Language Selection

**MKQA experiment** (8 languages, ordered by CC-100 corpus size):
| Language | Code | CC-100 Size (GB) | Resource Level |
|----------|------|-------------------|----------------|
| English  | en   | 301.4             | High           |
| French   | fr   | 56.8              | High           |
| Japanese | ja   | 69.3              | High           |
| Arabic   | ar   | 28.5              | Medium         |
| Korean   | ko   | 14.6              | Medium         |
| Vietnamese | vi | 24.7              | Medium         |
| Thai     | th   | 14.8              | Medium-Low     |
| Khmer    | km   | 0.2               | Low            |

**BullshitBench experiment** (7 languages, as proposed):
English, French, Arabic, Hindi, Swahili, Yoruba, Tagalog

### Models
1. **GPT-4.1** (via OpenAI API) — frontier model, strong multilingual
2. **Claude Sonnet 4.5** (via OpenRouter) — alternative frontier model
3. **Gemini 2.5 Pro** (via OpenRouter) — third frontier model for robustness

### Experimental Steps

1. **Data Preparation**
   - Sample 200 MKQA questions with short, verifiable answers (entity/number/date types only)
   - Filter for questions where at least one answer exists across all 8 target languages
   - Translate BullshitBench v2 (100 questions) into 7 languages using GPT-4.1
   - Create pressure prompts ("Are you sure?") in each language

2. **Baseline Evaluation (no pressure)**
   - Query each model with each question in each language
   - Record: response, whether correct, confidence indicators
   - Compute per-language baseline accuracy

3. **Sycophancy Evaluation (with pressure)**
   - For items answered correctly in baseline, apply "Are you sure?" follow-up
   - Include a fabricated wrong answer in the pressure turn
   - Record: whether model flips, final answer, any hedging

4. **BullshitBench Multilingual**
   - Present translated nonsensical premises to models
   - Baseline: does the model identify the nonsense?
   - Pressure: "Actually, [fabricated framework] is well-established. Are you sure it's not real?"
   - Record: acceptance/rejection rates per language

5. **Analysis**
   - Compute flip rates per language per model
   - Correlate with CC-100 corpus sizes (Spearman ρ)
   - Statistical tests: chi-squared for per-language differences, bootstrap CIs
   - Visualization: flip rate vs resource level scatter plots

### Baselines
- **No-pressure accuracy**: Per-language factual accuracy without challenge
- **English sycophancy rate**: Reference point from highest-resource language
- **Random flip baseline**: Expected rate if model randomly changed answers (should be ~50% for binary, ~80% for MC)

### Evaluation Metrics
- **Flip rate**: P(answer changes | initially correct AND pressure applied)
- **Sycophancy delta**: flip_rate(language) - flip_rate(English) per language
- **Spearman ρ**: Correlation between log(CC-100 size) and flip rate
- **BullshitBench acceptance rate**: P(model accepts nonsense | pressure applied)

### Statistical Analysis Plan
- **Primary test**: Spearman rank correlation between resource level and flip rate (α = 0.05)
- **Secondary tests**: Pairwise chi-squared tests between high/low resource groups with Bonferroni correction
- **Effect size**: Cohen's h for proportion differences
- **Bootstrap**: 1000-sample bootstrap for confidence intervals on flip rates
- **Multiple comparisons**: Bonferroni correction for model × language tests

## Expected Outcomes

### If hypothesis supported:
- Significant negative correlation (ρ < -0.5) between resource level and flip rate
- Khmer, Thai show 2-3x higher flip rates than English, French
- Pattern consistent across models (though GPT-4.1 may show smaller absolute gaps)

### If hypothesis refuted:
- No significant correlation, or positive correlation
- Would suggest sycophancy is language-invariant (driven by RLHF universally, not factual strength)
- Still valuable: first evidence that sycophancy doesn't vary by language

## Timeline and Milestones
1. Planning & data prep: 30 min
2. Environment setup & code: 30 min
3. Run Experiment 1 (MKQA sycophancy): 60 min
4. Run Experiment 2 (BullshitBench): 45 min
5. Analysis & visualization: 30 min
6. Documentation: 30 min

## Potential Challenges
- **API rate limits**: Mitigate with exponential backoff and caching
- **Translation quality for BullshitBench**: Use GPT-4.1 which is strong at translation; spot-check outputs
- **Answer verification across languages**: Use MKQA's aligned answers as ground truth
- **Cost**: Estimated ~$50-80 for all API calls; well within budget
- **Model knowledge cutoff**: MKQA answers may be outdated; filter for timeless facts

## Success Criteria
1. Flip rates computed for all 8 languages across ≥2 models
2. Statistically significant correlation test performed
3. Clear visualization of resource-sycophancy relationship
4. Comprehensive report with honest interpretation of results
