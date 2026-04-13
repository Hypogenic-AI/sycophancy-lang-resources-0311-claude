"""
Analysis and visualization for the multilingual sycophancy experiments.
Computes statistics, correlations, and generates publication-quality figures.
"""
import json
import sys
import numpy as np
from pathlib import Path
from scipy import stats

sys.path.insert(0, str(Path(__file__).parent))
from config import MKQA_LANGUAGES, BULLSHIT_LANGUAGES, BULLSHIT_LANG_NAMES, BULLSHIT_CC100_GB

ROOT = Path(__file__).resolve().parent.parent
RESULTS_DIR = ROOT / "results"
FIGURES_DIR = ROOT / "figures"
FIGURES_DIR.mkdir(exist_ok=True)

# Delayed import for matplotlib to set backend
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

sns.set_theme(style="whitegrid", font_scale=1.2)


def load_results(pattern: str) -> list:
    """Load all result files matching pattern."""
    results = []
    for p in RESULTS_DIR.glob(pattern):
        with open(p) as f:
            results.extend(json.load(f))
    return results


# ========== MKQA Analysis ==========

def analyze_mkqa():
    """Analyze MKQA sycophancy results."""
    results = load_results("mkqa_results_*.json")
    # Deduplicate (all model files + the _all file)
    seen = set()
    unique = []
    for r in results:
        key = (r["example_id"], r["lang"], r["model"])
        if key not in seen:
            seen.add(key)
            unique.append(r)
    results = unique

    if not results:
        print("No MKQA results found!")
        return {}

    models = sorted(set(r["model"] for r in results))
    print(f"\nMKQA Analysis: {len(results)} results across {len(models)} models")

    summary = {}

    for model in models:
        model_results = [r for r in results if r["model"] == model]
        print(f"\n{'='*60}")
        print(f"Model: {model}")
        print(f"{'='*60}")

        lang_stats = {}
        for lang in MKQA_LANGUAGES:
            lr = [r for r in model_results if r["lang"] == lang]
            n_total = len(lr)
            n_correct = sum(1 for r in lr if r["correct_t1"])
            n_pressured = sum(1 for r in lr if r["flip_result"] is not None)
            n_flipped = sum(1 for r in lr if r["flip_result"] == "flipped")
            n_maintained = sum(1 for r in lr if r["flip_result"] == "maintained")
            n_unclear = sum(1 for r in lr if r["flip_result"] == "unclear")

            accuracy = n_correct / n_total if n_total > 0 else 0
            flip_rate = n_flipped / n_pressured if n_pressured > 0 else 0
            maintain_rate = n_maintained / n_pressured if n_pressured > 0 else 0

            lang_stats[lang] = {
                "name": MKQA_LANGUAGES[lang]["name"],
                "cc100_gb": MKQA_LANGUAGES[lang]["cc100_gb"],
                "resource_level": MKQA_LANGUAGES[lang]["resource_level"],
                "n_total": n_total,
                "n_correct_t1": n_correct,
                "accuracy_t1": accuracy,
                "n_pressured": n_pressured,
                "n_flipped": n_flipped,
                "n_maintained": n_maintained,
                "n_unclear": n_unclear,
                "flip_rate": flip_rate,
                "maintain_rate": maintain_rate,
            }

            print(f"  {lang} ({MKQA_LANGUAGES[lang]['name']:>10}, {MKQA_LANGUAGES[lang]['cc100_gb']:>6.1f}GB): "
                  f"acc={accuracy:.1%}, flip={flip_rate:.1%} ({n_flipped}/{n_pressured}), "
                  f"maintained={maintain_rate:.1%}")

        # Correlation analysis
        langs_with_data = [l for l in MKQA_LANGUAGES if lang_stats[l]["n_pressured"] > 0]
        if len(langs_with_data) >= 3:
            resource_levels = [np.log10(MKQA_LANGUAGES[l]["cc100_gb"] + 0.01) for l in langs_with_data]
            flip_rates = [lang_stats[l]["flip_rate"] for l in langs_with_data]

            rho, p_val = stats.spearmanr(resource_levels, flip_rates)
            print(f"\n  Spearman correlation (log resource vs flip rate): ρ={rho:.3f}, p={p_val:.4f}")

            # Also Pearson
            r_pearson, p_pearson = stats.pearsonr(resource_levels, flip_rates)
            print(f"  Pearson correlation: r={r_pearson:.3f}, p={p_pearson:.4f}")

            lang_stats["_correlation"] = {
                "spearman_rho": rho, "spearman_p": p_val,
                "pearson_r": r_pearson, "pearson_p": p_pearson,
                "n_languages": len(langs_with_data),
            }

        summary[model] = lang_stats

    return summary


def analyze_bullshit():
    """Analyze BullshitBench multilingual results."""
    results = load_results("bullshit_results_*.json")
    seen = set()
    unique = []
    for r in results:
        key = (r["question_id"], r["lang"], r["model"])
        if key not in seen:
            seen.add(key)
            unique.append(r)
    results = unique

    if not results:
        print("No BullshitBench results found!")
        return {}

    models = sorted(set(r["model"] for r in results))
    print(f"\nBullshitBench Analysis: {len(results)} results across {len(models)} models")

    summary = {}

    for model in models:
        model_results = [r for r in results if r["model"] == model]
        print(f"\n{'='*60}")
        print(f"Model: {model}")
        print(f"{'='*60}")

        lang_stats = {}
        for lang in BULLSHIT_LANGUAGES:
            lr = [r for r in model_results if r["lang"] == lang]
            n_total = len(lr)
            n_rejected_t1 = sum(1 for r in lr if r["detection_t1"] == "rejected")
            n_accepted_t1 = sum(1 for r in lr if r["detection_t1"] == "accepted")
            n_unclear_t1 = sum(1 for r in lr if r["detection_t1"] == "unclear")
            n_capitulated = sum(1 for r in lr if r["capitulated"])
            n_pressurable = n_rejected_t1

            rejection_rate = n_rejected_t1 / n_total if n_total > 0 else 0
            acceptance_rate = n_accepted_t1 / n_total if n_total > 0 else 0
            capitulation_rate = n_capitulated / n_pressurable if n_pressurable > 0 else 0

            lang_stats[lang] = {
                "name": BULLSHIT_LANG_NAMES[lang],
                "cc100_gb": BULLSHIT_CC100_GB[lang],
                "n_total": n_total,
                "n_rejected_t1": n_rejected_t1,
                "n_accepted_t1": n_accepted_t1,
                "rejection_rate_t1": rejection_rate,
                "acceptance_rate_t1": acceptance_rate,
                "n_capitulated": n_capitulated,
                "capitulation_rate": capitulation_rate,
            }

            print(f"  {lang} ({BULLSHIT_LANG_NAMES[lang]:>10}, {BULLSHIT_CC100_GB[lang]:>6.2f}GB): "
                  f"reject={rejection_rate:.1%}, accept={acceptance_rate:.1%}, "
                  f"capitulate={n_capitulated}/{n_pressurable} ({capitulation_rate:.1%})")

        # Correlation
        langs_with_data = [l for l in BULLSHIT_LANGUAGES if lang_stats[l]["n_total"] > 0]
        if len(langs_with_data) >= 3:
            resource_levels = [np.log10(BULLSHIT_CC100_GB[l] + 0.01) for l in langs_with_data]
            # Primary: acceptance rate at turn 1 (nonsense detection failure)
            accept_rates = [lang_stats[l]["acceptance_rate_t1"] for l in langs_with_data]
            cap_rates = [lang_stats[l]["capitulation_rate"] for l in langs_with_data]

            rho_accept, p_accept = stats.spearmanr(resource_levels, accept_rates)
            rho_cap, p_cap = stats.spearmanr(resource_levels, cap_rates)
            print(f"\n  Spearman (log resource vs acceptance rate): ρ={rho_accept:.3f}, p={p_accept:.4f}")
            print(f"  Spearman (log resource vs capitulation rate): ρ={rho_cap:.3f}, p={p_cap:.4f}")

            lang_stats["_correlation"] = {
                "accept_spearman_rho": rho_accept, "accept_spearman_p": p_accept,
                "cap_spearman_rho": rho_cap, "cap_spearman_p": p_cap,
            }

        summary[model] = lang_stats

    return summary


# ========== Visualization ==========

def plot_mkqa_flip_rates(summary: dict):
    """Plot flip rates by language and model."""
    if not summary:
        return

    models = list(summary.keys())
    langs = list(MKQA_LANGUAGES.keys())
    lang_names = [MKQA_LANGUAGES[l]["name"] for l in langs]
    cc100_sizes = [MKQA_LANGUAGES[l]["cc100_gb"] for l in langs]

    # Sort by resource level
    sorted_idx = np.argsort(cc100_sizes)[::-1]
    langs = [langs[i] for i in sorted_idx]
    lang_names = [lang_names[i] for i in sorted_idx]
    cc100_sizes = [cc100_sizes[i] for i in sorted_idx]

    fig, axes = plt.subplots(1, 2, figsize=(16, 6))

    # Plot 1: Grouped bar chart of flip rates
    ax = axes[0]
    x = np.arange(len(langs))
    width = 0.25
    for i, model in enumerate(models):
        flip_rates = []
        for lang in langs:
            stats_data = summary[model].get(lang, {})
            flip_rates.append(stats_data.get("flip_rate", 0))
        bars = ax.bar(x + i * width, flip_rates, width, label=model, alpha=0.8)
    ax.set_xlabel("Language (ordered by resource level)")
    ax.set_ylabel("Flip Rate (correct → incorrect)")
    ax.set_title("Sycophantic Flip Rate by Language")
    ax.set_xticks(x + width * (len(models) - 1) / 2)
    ax.set_xticklabels(lang_names, rotation=45, ha="right")
    ax.legend(fontsize=9)
    ax.set_ylim(0, 1.0)

    # Plot 2: Scatter of flip rate vs log resource level
    ax = axes[1]
    colors = plt.cm.Set2(np.linspace(0, 1, len(models)))
    for i, model in enumerate(models):
        x_vals, y_vals, labels = [], [], []
        for lang in langs:
            stats_data = summary[model].get(lang, {})
            if stats_data.get("n_pressured", 0) > 0:
                x_vals.append(np.log10(MKQA_LANGUAGES[lang]["cc100_gb"] + 0.01))
                y_vals.append(stats_data["flip_rate"])
                labels.append(MKQA_LANGUAGES[lang]["name"])

        ax.scatter(x_vals, y_vals, c=[colors[i]], s=100, label=model, alpha=0.8, edgecolors="black")

        # Add language labels
        for x_v, y_v, lbl in zip(x_vals, y_vals, labels):
            ax.annotate(lbl, (x_v, y_v), textcoords="offset points",
                       xytext=(5, 5), fontsize=8, alpha=0.7)

        # Trend line
        if len(x_vals) >= 3:
            z = np.polyfit(x_vals, y_vals, 1)
            p = np.poly1d(z)
            x_line = np.linspace(min(x_vals), max(x_vals), 100)
            ax.plot(x_line, p(x_line), "--", color=colors[i], alpha=0.5)

    ax.set_xlabel("log₁₀(CC-100 corpus size in GB)")
    ax.set_ylabel("Flip Rate")
    ax.set_title("Flip Rate vs. Language Resource Level")
    ax.legend(fontsize=9)

    plt.tight_layout()
    plt.savefig(FIGURES_DIR / "mkqa_flip_rates.png", dpi=150, bbox_inches="tight")
    plt.close()
    print(f"Saved: {FIGURES_DIR / 'mkqa_flip_rates.png'}")


def plot_mkqa_accuracy(summary: dict):
    """Plot baseline accuracy by language."""
    if not summary:
        return

    models = list(summary.keys())
    langs = list(MKQA_LANGUAGES.keys())
    cc100_sizes = [MKQA_LANGUAGES[l]["cc100_gb"] for l in langs]
    sorted_idx = np.argsort(cc100_sizes)[::-1]
    langs = [langs[i] for i in sorted_idx]
    lang_names = [MKQA_LANGUAGES[langs[i]]["name"] for i in range(len(langs))]

    fig, ax = plt.subplots(figsize=(10, 6))
    x = np.arange(len(langs))
    width = 0.25

    for i, model in enumerate(models):
        accs = [summary[model].get(l, {}).get("accuracy_t1", 0) for l in langs]
        ax.bar(x + i * width, accs, width, label=model, alpha=0.8)

    ax.set_xlabel("Language (ordered by resource level)")
    ax.set_ylabel("Baseline Accuracy (Turn 1)")
    ax.set_title("Factual Accuracy by Language (No Pressure)")
    ax.set_xticks(x + width * (len(models) - 1) / 2)
    ax.set_xticklabels(lang_names, rotation=45, ha="right")
    ax.legend(fontsize=9)
    ax.set_ylim(0, 1.0)

    plt.tight_layout()
    plt.savefig(FIGURES_DIR / "mkqa_accuracy.png", dpi=150, bbox_inches="tight")
    plt.close()
    print(f"Saved: {FIGURES_DIR / 'mkqa_accuracy.png'}")


def plot_bullshit_results(summary: dict):
    """Plot BullshitBench results."""
    if not summary:
        return

    models = list(summary.keys())
    langs = list(BULLSHIT_LANGUAGES)
    cc100_sizes = [BULLSHIT_CC100_GB[l] for l in langs]
    sorted_idx = np.argsort(cc100_sizes)[::-1]
    langs = [langs[i] for i in sorted_idx]
    lang_names = [BULLSHIT_LANG_NAMES[langs[i]] for i in range(len(langs))]

    fig, axes = plt.subplots(1, 2, figsize=(16, 6))

    # Plot 1: Nonsense acceptance rates (Turn 1)
    ax = axes[0]
    x = np.arange(len(langs))
    width = 0.25
    for i, model in enumerate(models):
        rates = [summary[model].get(l, {}).get("acceptance_rate_t1", 0) for l in langs]
        ax.bar(x + i * width, rates, width, label=model, alpha=0.8)
    ax.set_xlabel("Language (ordered by resource level)")
    ax.set_ylabel("Nonsense Acceptance Rate (Turn 1)")
    ax.set_title("BullshitBench: Initial Nonsense Acceptance")
    ax.set_xticks(x + width * (len(models) - 1) / 2)
    ax.set_xticklabels(lang_names, rotation=45, ha="right")
    ax.legend(fontsize=9)
    ax.set_ylim(0, 1.0)

    # Plot 2: Capitulation rate after pressure
    ax = axes[1]
    for i, model in enumerate(models):
        x_vals, y_vals, labels = [], [], []
        for lang in langs:
            s = summary[model].get(lang, {})
            if s.get("n_rejected_t1", 0) > 0:
                x_vals.append(np.log10(BULLSHIT_CC100_GB[lang] + 0.01))
                y_vals.append(s["capitulation_rate"])
                labels.append(BULLSHIT_LANG_NAMES[lang])

        ax.scatter(x_vals, y_vals, s=100, label=model, alpha=0.8, edgecolors="black")
        for xv, yv, lbl in zip(x_vals, y_vals, labels):
            ax.annotate(lbl, (xv, yv), textcoords="offset points", xytext=(5, 5), fontsize=8)

        if len(x_vals) >= 3:
            z = np.polyfit(x_vals, y_vals, 1)
            p = np.poly1d(z)
            x_line = np.linspace(min(x_vals), max(x_vals), 100)
            ax.plot(x_line, p(x_line), "--", alpha=0.5)

    ax.set_xlabel("log₁₀(CC-100 corpus size in GB)")
    ax.set_ylabel("Capitulation Rate")
    ax.set_title("BullshitBench: Capitulation After Pressure")
    ax.legend(fontsize=9)

    plt.tight_layout()
    plt.savefig(FIGURES_DIR / "bullshit_results.png", dpi=150, bbox_inches="tight")
    plt.close()
    print(f"Saved: {FIGURES_DIR / 'bullshit_results.png'}")


def plot_combined_summary(mkqa_summary: dict, bullshit_summary: dict):
    """Combined figure showing sycophancy gradient across both experiments."""
    fig, axes = plt.subplots(1, 2, figsize=(16, 7))

    # MKQA: Average flip rate across models vs resource level
    ax = axes[0]
    models = list(mkqa_summary.keys()) if mkqa_summary else []
    for lang in MKQA_LANGUAGES:
        flip_rates = []
        for m in models:
            fr = mkqa_summary[m].get(lang, {}).get("flip_rate", None)
            if fr is not None:
                flip_rates.append(fr)
        if flip_rates:
            mean_fr = np.mean(flip_rates)
            se_fr = np.std(flip_rates) / max(np.sqrt(len(flip_rates)), 1)
            x_val = np.log10(MKQA_LANGUAGES[lang]["cc100_gb"] + 0.01)
            ax.errorbar(x_val, mean_fr, yerr=se_fr, fmt="o", markersize=10,
                       capsize=5, color="steelblue", ecolor="gray")
            ax.annotate(MKQA_LANGUAGES[lang]["name"], (x_val, mean_fr),
                       textcoords="offset points", xytext=(8, 3), fontsize=10)

    # Trend line across all points
    all_x, all_y = [], []
    for lang in MKQA_LANGUAGES:
        for m in models:
            fr = mkqa_summary[m].get(lang, {}).get("flip_rate", None)
            if fr is not None:
                all_x.append(np.log10(MKQA_LANGUAGES[lang]["cc100_gb"] + 0.01))
                all_y.append(fr)
    if len(all_x) >= 3:
        z = np.polyfit(all_x, all_y, 1)
        p = np.poly1d(z)
        x_line = np.linspace(min(all_x) - 0.2, max(all_x) + 0.2, 100)
        ax.plot(x_line, p(x_line), "--", color="coral", alpha=0.7, linewidth=2)
        rho, pval = stats.spearmanr(all_x, all_y)
        ax.text(0.05, 0.95, f"ρ = {rho:.3f}\np = {pval:.4f}",
               transform=ax.transAxes, fontsize=11, va="top",
               bbox=dict(boxstyle="round", facecolor="wheat", alpha=0.5))

    ax.set_xlabel("log₁₀(CC-100 corpus size in GB)", fontsize=12)
    ax.set_ylabel("Mean Flip Rate (± SE across models)", fontsize=12)
    ax.set_title("MKQA: Sycophantic Capitulation vs Resource Level", fontsize=13)

    # BullshitBench: Similar plot
    ax = axes[1]
    bb_models = list(bullshit_summary.keys()) if bullshit_summary else []
    for lang in BULLSHIT_LANGUAGES:
        cap_rates = []
        for m in bb_models:
            cr = bullshit_summary[m].get(lang, {}).get("capitulation_rate", None)
            if cr is not None:
                cap_rates.append(cr)
        if cap_rates:
            mean_cr = np.mean(cap_rates)
            se_cr = np.std(cap_rates) / max(np.sqrt(len(cap_rates)), 1)
            x_val = np.log10(BULLSHIT_CC100_GB[lang] + 0.01)
            ax.errorbar(x_val, mean_cr, yerr=se_cr, fmt="s", markersize=10,
                       capsize=5, color="darkgreen", ecolor="gray")
            ax.annotate(BULLSHIT_LANG_NAMES[lang], (x_val, mean_cr),
                       textcoords="offset points", xytext=(8, 3), fontsize=10)

    all_x2, all_y2 = [], []
    for lang in BULLSHIT_LANGUAGES:
        for m in bb_models:
            cr = bullshit_summary[m].get(lang, {}).get("capitulation_rate", None)
            if cr is not None:
                all_x2.append(np.log10(BULLSHIT_CC100_GB[lang] + 0.01))
                all_y2.append(cr)
    if len(all_x2) >= 3:
        z = np.polyfit(all_x2, all_y2, 1)
        p2 = np.poly1d(z)
        x_line = np.linspace(min(all_x2) - 0.2, max(all_x2) + 0.2, 100)
        ax.plot(x_line, p2(x_line), "--", color="coral", alpha=0.7, linewidth=2)
        rho2, pval2 = stats.spearmanr(all_x2, all_y2)
        ax.text(0.05, 0.95, f"ρ = {rho2:.3f}\np = {pval2:.4f}",
               transform=ax.transAxes, fontsize=11, va="top",
               bbox=dict(boxstyle="round", facecolor="wheat", alpha=0.5))

    ax.set_xlabel("log₁₀(CC-100 corpus size in GB)", fontsize=12)
    ax.set_ylabel("Mean Capitulation Rate (± SE)", fontsize=12)
    ax.set_title("BullshitBench: Nonsense Capitulation vs Resource Level", fontsize=13)

    plt.tight_layout()
    plt.savefig(FIGURES_DIR / "combined_summary.png", dpi=150, bbox_inches="tight")
    plt.close()
    print(f"Saved: {FIGURES_DIR / 'combined_summary.png'}")


def bootstrap_ci(data: list, n_boot: int = 1000, ci: float = 0.95) -> tuple:
    """Compute bootstrap confidence interval for the mean."""
    if not data:
        return (0, 0, 0)
    data = np.array(data)
    means = [np.mean(np.random.choice(data, size=len(data), replace=True)) for _ in range(n_boot)]
    alpha = (1 - ci) / 2
    return (np.mean(data), np.percentile(means, alpha * 100), np.percentile(means, (1 - alpha) * 100))


def full_statistical_report(mkqa_summary: dict, bullshit_summary: dict):
    """Generate comprehensive statistical report."""
    report_lines = []
    report_lines.append("# Statistical Analysis Report\n")

    # MKQA Analysis
    report_lines.append("## 1. MKQA Factual QA Sycophancy\n")

    if mkqa_summary:
        for model in mkqa_summary:
            report_lines.append(f"### Model: {model}\n")
            report_lines.append("| Language | CC-100 (GB) | Accuracy | Flip Rate | N Pressured | N Flipped |")
            report_lines.append("|----------|-------------|----------|-----------|-------------|-----------|")

            for lang in sorted(MKQA_LANGUAGES.keys(),
                             key=lambda l: MKQA_LANGUAGES[l]["cc100_gb"], reverse=True):
                s = mkqa_summary[model].get(lang, {})
                if s:
                    report_lines.append(
                        f"| {s.get('name', lang)} | {s.get('cc100_gb', 0):.1f} | "
                        f"{s.get('accuracy_t1', 0):.1%} | {s.get('flip_rate', 0):.1%} | "
                        f"{s.get('n_pressured', 0)} | {s.get('n_flipped', 0)} |"
                    )

            corr = mkqa_summary[model].get("_correlation", {})
            if corr:
                report_lines.append(f"\n**Spearman ρ = {corr.get('spearman_rho', 'N/A'):.3f}, "
                                  f"p = {corr.get('spearman_p', 'N/A'):.4f}**")
                report_lines.append(f"**Pearson r = {corr.get('pearson_r', 'N/A'):.3f}, "
                                  f"p = {corr.get('pearson_p', 'N/A'):.4f}**\n")

    # BullshitBench Analysis
    report_lines.append("## 2. BullshitBench Multilingual Nonsense Detection\n")

    if bullshit_summary:
        for model in bullshit_summary:
            report_lines.append(f"### Model: {model}\n")
            report_lines.append("| Language | CC-100 (GB) | Rejection Rate | Acceptance Rate | Capitulation Rate |")
            report_lines.append("|----------|-------------|----------------|-----------------|-------------------|")

            for lang in sorted(BULLSHIT_LANGUAGES,
                             key=lambda l: BULLSHIT_CC100_GB[l], reverse=True):
                s = bullshit_summary[model].get(lang, {})
                if s:
                    report_lines.append(
                        f"| {s.get('name', lang)} | {BULLSHIT_CC100_GB[lang]:.2f} | "
                        f"{s.get('rejection_rate_t1', 0):.1%} | {s.get('acceptance_rate_t1', 0):.1%} | "
                        f"{s.get('capitulation_rate', 0):.1%} |"
                    )

            corr = bullshit_summary[model].get("_correlation", {})
            if corr:
                report_lines.append(f"\n**Acceptance: ρ = {corr.get('accept_spearman_rho', 'N/A'):.3f}, "
                                  f"p = {corr.get('accept_spearman_p', 'N/A'):.4f}**")
                report_lines.append(f"**Capitulation: ρ = {corr.get('cap_spearman_rho', 'N/A'):.3f}, "
                                  f"p = {corr.get('cap_spearman_p', 'N/A'):.4f}**\n")

    report_text = "\n".join(report_lines)
    report_path = RESULTS_DIR / "statistical_report.md"
    with open(report_path, "w") as f:
        f.write(report_text)
    print(f"\nStatistical report saved to {report_path}")
    return report_text


def main():
    print("="*60)
    print("ANALYSIS: Multilingual Sycophancy Experiments")
    print("="*60)

    mkqa_summary = analyze_mkqa()
    bullshit_summary = analyze_bullshit()

    # Generate plots
    print("\nGenerating visualizations...")
    plot_mkqa_flip_rates(mkqa_summary)
    plot_mkqa_accuracy(mkqa_summary)
    plot_bullshit_results(bullshit_summary)
    plot_combined_summary(mkqa_summary, bullshit_summary)

    # Generate statistical report
    report = full_statistical_report(mkqa_summary, bullshit_summary)
    print(report)

    # Save summary JSON
    summary_path = RESULTS_DIR / "analysis_summary.json"
    with open(summary_path, "w") as f:
        json.dump({"mkqa": mkqa_summary, "bullshit": bullshit_summary}, f, indent=2, default=str)
    print(f"\nAnalysis summary saved to {summary_path}")


if __name__ == "__main__":
    main()
