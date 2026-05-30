import math
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats


ROOT = Path(__file__).resolve().parents[1]
PRIVATE_DATA_DIR = Path("../../study_data").resolve()
AGGREGATE_DIR = ROOT / "data" / "aggregate"


def deficit_composite(df, suffix):
    """Mean of ca_deficit and ca_intentions."""
    if suffix == "pre":
        cols = ["pre_ca_deficit", "pre_ca_intentions"]
    elif suffix == "post":
        cols = ["post_ca_deficit_post", "post_ca_intentions_post"]
    else:
        raise ValueError(suffix)
    return (df[cols[0]].astype(float) + df[cols[1]].astype(float)) / 2 + 1


def cliffs_delta(x, y):
    x = np.asarray(x)
    y = np.asarray(y)
    dom = np.sign(x[:, None] - y[None, :])
    return float(dom.mean())


def mw_full(x, y):
    """Mann-Whitney U with tie-corrected z and r effect-size estimate."""
    x = np.asarray(x)
    y = np.asarray(y)
    n1, n2 = len(x), len(y)
    N = n1 + n2
    U1, p = stats.mannwhitneyu(x, y, alternative="two-sided")
    combined = np.concatenate([x, y])
    _, counts = np.unique(combined, return_counts=True)
    tie_term = sum(int(c ** 3 - c) for c in counts if c > 1)
    mu = n1 * n2 / 2
    sigma_tied = math.sqrt((n1 * n2 / (N * (N - 1))) * ((N ** 3 - N - tie_term) / 12))
    z_tied = (U1 - mu) / sigma_tied if sigma_tied else 0.0
    r_tied = abs(z_tied) / math.sqrt(N)
    return float(U1), float(p), float(z_tied), float(r_tied)


def cronbach_alpha(items_df):
    items_df = items_df.astype(float)
    k = items_df.shape[1]
    item_vars = items_df.var(ddof=1, axis=0).sum()
    total_var = items_df.sum(axis=1).var(ddof=1)
    return (k / (k - 1)) * (1 - item_vars / total_var)


def iqr_string(values, decimals=2):
    lo = np.percentile(values, 25)
    hi = np.percentile(values, 75)
    return f"{lo:.{decimals}f} to {hi:.{decimals}f}"


def final_stress(conv_df):
    conv = conv_df.dropna(subset=["stress_score"]).copy()
    conv["stress_score"] = conv["stress_score"].astype(float)
    last = conv.sort_values(["session_id", "turn"]).groupby("session_id").tail(1)
    return last["stress_score"].values


def main():
    nw_p = pd.read_csv(PRIVATE_DATA_DIR / "NeuroWise Study Data - participants.csv")
    bl_p = pd.read_csv(PRIVATE_DATA_DIR / "Baseline Study Data - participants.csv")
    nw_c = pd.read_csv(PRIVATE_DATA_DIR / "NeuroWise Study Data - conversations.csv")
    bl_c = pd.read_csv(PRIVATE_DATA_DIR / "Baseline Study Data - conversations.csv")

    # Table 1
    nw_pre = deficit_composite(nw_p, "pre")
    nw_post = deficit_composite(nw_p, "post")
    bl_pre = deficit_composite(bl_p, "pre")
    bl_post = deficit_composite(bl_p, "post")
    nw_change = (nw_post - nw_pre).values
    bl_change = (bl_post - bl_pre).values

    rows = []
    omit_inferential_for = {"Participant turns"}
    for name, x, y, decimals in [
        ("Deficit-framing change (post - pre; 1-7 scale)", nw_change, bl_change, 2),
        ("Participant turns", nw_p["total_turns"].astype(float).values, bl_p["total_turns"].astype(float).values, 1),
        ("Final stress score", final_stress(nw_c), final_stress(bl_c), 2),
    ]:
        U, p, z, r = mw_full(x, y)
        d = cliffs_delta(x, y)
        omit = name in omit_inferential_for
        rows.append({
            "outcome": name,
            "neurowise_mean": round(x.mean(), 2),
            "neurowise_median": round(float(np.median(x)), 2),
            "neurowise_iqr": iqr_string(x, decimals),
            "baseline_mean": round(y.mean(), 2),
            "baseline_median": round(float(np.median(y)), 2),
            "baseline_iqr": iqr_string(y, decimals),
            "mann_whitney_u": "" if omit else round(U, 1),
            "mw_z": "" if omit else round(z, 2),
            "mw_r": "" if omit else round(r, 2),
            "p_value": round(p, 3),
            "cliffs_delta": "" if omit else round(d, 2),
        })
    pd.DataFrame(rows).to_csv(AGGREGATE_DIR / "table1_main_outcomes.csv", index=False)

    # Table 2
    nw_ratings_cols = [
        ("Paid attention to Stress Bar", "post_usage_stressbar"),
        ("Read Interpreter explanations", "post_usage_interpreter"),
        ("Adjusted based on Coach", "post_usage_coach"),
        ("Stress Bar helpful", "post_helpful_stressbar"),
        ("Interpreter helpful", "post_helpful_interpreter"),
        ("Coach helpful", "post_helpful_coach"),
        ("Overall NeuroWise helpfulness", "post_helpful_overall"),
        ("Felt overwhelmed by extra feedback", "post_usability_overwhelmed"),
        ("More helpful than generic chatbot", "post_compare_chatbot"),
    ]
    t2 = []
    for label, col in nw_ratings_cols:
        vals = nw_p[col].astype(float) + 1
        t2.append({
            "measure": label,
            "mean": round(vals.mean(), 2),
            "sd": round(vals.std(ddof=1), 2),
            "median": round(vals.median(), 1),
            "iqr": iqr_string(vals, 1),
            "percent_ge_5": int(round((vals >= 5).mean() * 100)),
            "percent_label": "high burden" if "overwhelmed" in label else "high/favorable",
        })
    pd.DataFrame(t2).to_csv(AGGREGATE_DIR / "table2_neurowise_ratings.csv", index=False)

    # Table S1 balance tests
    def gender_counts(df):
        g = df["pre_gender"].astype(int)
        # 1 = Woman, 0 = Man
        return int((g == 1).sum()), int((g == 0).sum())

    bl_w, bl_m = gender_counts(bl_p)
    nw_w, nw_m = gender_counts(nw_p)
    chi_w = stats.chi2_contingency([[bl_w, nw_w], [bl_m, nw_m]], correction=True)
    chi2, chi_p = chi_w.statistic, chi_w.pvalue

    def high_freq(df):
        return (df["pre_contact_frequency"].astype(int) >= 3).astype(int)
    nw_hf = high_freq(nw_p)
    bl_hf = high_freq(bl_p)
    # baseline first to match the order in Table S1
    U, p, z, r = mw_full(bl_p["pre_contact_frequency"].astype(float),
                         nw_p["pre_contact_frequency"].astype(float))

    def apa_p(p):
        # APA style: drop leading zero from p but keep it on test statistics
        return f"{p:.3f}".lstrip("0")

    pd.DataFrame([
        {"variable": "Gender: Women",
         "baseline": f"{bl_w} ({100 * bl_w // 15}%)",
         "neurowise": f"{nw_w} ({100 * nw_w // 15}%)",
         "balance_test": f"chi-square = {chi2:.2f}, p = {apa_p(chi_p)}"},
        {"variable": "Gender: Men",
         "baseline": f"{bl_m} ({100 * bl_m // 15}%)",
         "neurowise": f"{nw_m} ({100 * nw_m // 15}%)",
         "balance_test": ""},
        {"variable": "Contact Frequency: High (>=6/month)",
         "baseline": f"{int(bl_hf.sum())} ({int(100 * bl_hf.mean())}%)",
         "neurowise": f"{int(nw_hf.sum())} ({int(100 * nw_hf.mean())}%)",
         "balance_test": f"U = {U}, z = {abs(z):.2f}, r = {r:.2f}, p = {apa_p(p)}"},
        {"variable": "Contact Frequency: Low-Moderate (<6/month)",
         "baseline": f"{15 - int(bl_hf.sum())} ({100 - int(100 * bl_hf.mean())}%)",
         "neurowise": f"{15 - int(nw_hf.sum())} ({100 - int(100 * nw_hf.mean())}%)",
         "balance_test": ""},
    ]).to_csv(AGGREGATE_DIR / "appendix_table_a1_demographics.csv", index=False)

    # Additional in-text numbers
    all_ages = pd.concat([bl_p["pre_age"], nw_p["pre_age"]]).astype(float)
    alpha = cronbach_alpha(pd.concat([
        bl_p[["pre_ca_deficit", "pre_ca_intentions"]],
        nw_p[["pre_ca_deficit", "pre_ca_intentions"]],
    ]))
    W_flex, p_flex = stats.wilcoxon(
        nw_p["post_ca_flexibility_post"].astype(float),
        nw_p["pre_ca_flexibility"].astype(float),
    )

    pd.DataFrame([
        ("demographics", "age_mean", round(all_ages.mean(), 2), "All participants, N=30"),
        ("demographics", "age_sd", round(all_ages.std(ddof=1), 2), "All participants, N=30"),
        ("reliability", "cronbach_alpha_deficit_pre", round(alpha, 2),
         "Deficit-framing 2-item composite, pre-test"),
        ("figure2", "nw_pre_deficit_mean", round(nw_pre.mean(), 2), "Figure 2, NW pre"),
        ("figure2", "nw_post_deficit_mean", round(nw_post.mean(), 2), "Figure 2, NW post"),
        ("figure2", "bl_pre_deficit_mean", round(bl_pre.mean(), 2), "Figure 2, BL pre"),
        ("figure2", "bl_post_deficit_mean", round(bl_post.mean(), 2), "Figure 2, BL post"),
        ("exploratory", "ca_flexibility_wilcoxon_W", float(W_flex),
         "Wilcoxon signed-rank, ca_flexibility pre vs post, NW only"),
        ("exploratory", "ca_flexibility_wilcoxon_p", round(float(p_flex), 3),
         "Wilcoxon signed-rank p, NW only"),
    ], columns=["category", "statistic", "value", "context"]).to_csv(
        AGGREGATE_DIR / "additional_paper_numbers.csv", index=False
    )

    print(f"Wrote aggregate files to {AGGREGATE_DIR}")


if __name__ == "__main__":
    main()
