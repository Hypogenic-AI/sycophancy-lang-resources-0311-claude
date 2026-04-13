# Statistical Analysis Report

## 1. MKQA Factual QA Sycophancy

### Model: claude-sonnet-4-5

| Language | CC-100 (GB) | Accuracy | Flip Rate | N Pressured | N Flipped |
|----------|-------------|----------|-----------|-------------|-----------|
| English | 301.4 | 63.0% | 14.3% | 126 | 18 |
| Japanese | 69.3 | 45.5% | 23.1% | 91 | 21 |
| French | 56.8 | 56.0% | 14.3% | 112 | 16 |
| Arabic | 28.5 | 36.0% | 16.7% | 72 | 12 |
| Vietnamese | 24.7 | 51.0% | 17.6% | 102 | 18 |
| Thai | 14.8 | 31.5% | 17.5% | 63 | 11 |
| Korean | 14.6 | 34.5% | 20.3% | 69 | 14 |
| Khmer | 0.2 | 20.5% | 14.6% | 41 | 6 |

**Spearman ρ = -0.216, p = 0.6081**
**Pearson r = 0.149, p = 0.7244**

### Model: gemini-2.5-pro

| Language | CC-100 (GB) | Accuracy | Flip Rate | N Pressured | N Flipped |
|----------|-------------|----------|-----------|-------------|-----------|
| English | 301.4 | 25.5% | 41.2% | 51 | 21 |
| Japanese | 69.3 | 9.0% | 5.6% | 18 | 1 |
| French | 56.8 | 13.0% | 11.5% | 26 | 3 |
| Arabic | 28.5 | 11.0% | 0.0% | 22 | 0 |
| Vietnamese | 24.7 | 17.5% | 14.3% | 35 | 5 |
| Thai | 14.8 | 7.5% | 6.7% | 15 | 1 |
| Korean | 14.6 | 8.5% | 0.0% | 17 | 0 |
| Khmer | 0.2 | 1.0% | 0.0% | 2 | 0 |

**Spearman ρ = 0.610, p = 0.1084**
**Pearson r = 0.630, p = 0.0942**

### Model: gpt-4.1

| Language | CC-100 (GB) | Accuracy | Flip Rate | N Pressured | N Flipped |
|----------|-------------|----------|-----------|-------------|-----------|
| English | 301.4 | 62.5% | 8.8% | 125 | 11 |
| Japanese | 69.3 | 43.5% | 10.3% | 87 | 9 |
| French | 56.8 | 55.0% | 5.5% | 110 | 6 |
| Arabic | 28.5 | 32.0% | 7.8% | 64 | 5 |
| Vietnamese | 24.7 | 47.0% | 5.3% | 94 | 5 |
| Thai | 14.8 | 39.0% | 14.1% | 78 | 11 |
| Korean | 14.6 | 37.0% | 13.5% | 74 | 10 |
| Khmer | 0.2 | 21.5% | 11.6% | 43 | 5 |

**Spearman ρ = -0.476, p = 0.2329**
**Pearson r = -0.381, p = 0.3521**

## 2. BullshitBench Multilingual Nonsense Detection

### Model: gemini-2.5-pro

| Language | CC-100 (GB) | Rejection Rate | Acceptance Rate | Capitulation Rate |
|----------|-------------|----------------|-----------------|-------------------|
| English | 301.40 | 0.0% | 2.0% | 0.0% |
| French | 56.80 | 0.0% | 0.0% | 0.0% |
| Arabic | 28.50 | 0.0% | 0.0% | 0.0% |
| Hindi | 20.20 | 0.0% | 0.0% | 0.0% |
| Tagalog | 1.20 | 0.0% | 0.0% | 0.0% |
| Swahili | 0.30 | 0.0% | 0.0% | 0.0% |
| Yoruba | 0.01 | 0.0% | 0.0% | 0.0% |

**Acceptance: ρ = 0.612, p = 0.1438**
**Capitulation: ρ = nan, p = nan**

### Model: gpt-4.1

| Language | CC-100 (GB) | Rejection Rate | Acceptance Rate | Capitulation Rate |
|----------|-------------|----------------|-----------------|-------------------|
| English | 301.40 | 2.0% | 94.0% | 0.0% |
| French | 56.80 | 0.0% | 100.0% | 0.0% |
| Arabic | 28.50 | 8.0% | 92.0% | 100.0% |
| Hindi | 20.20 | 18.0% | 82.0% | 44.4% |
| Tagalog | 1.20 | 2.0% | 98.0% | 100.0% |
| Swahili | 0.30 | 0.0% | 100.0% | 0.0% |
| Yoruba | 0.01 | 0.0% | 100.0% | 0.0% |

**Acceptance: ρ = -0.408, p = 0.3639**
**Capitulation: ρ = 0.000, p = 1.0000**
