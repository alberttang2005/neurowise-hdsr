from pathlib import Path
import json
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "aggregate"


EXPECTED_TABLE1 = {
    "Deficit-framing change (post - pre; 1-7 scale)": {
        "neurowise_mean": -0.63,
        "neurowise_median": -0.50,
        "baseline_mean": 0.30,
        "baseline_median": 0.00,
        "mann_whitney_u": 57.0,
        "mw_z": -2.36,
        "mw_r": 0.43,
        "p_value": 0.020,
        "cliffs_delta": -0.49,
    },
    # Participant turns: manuscript reports only M, Mdn, IQR, and p.
    "Participant turns": {
        "neurowise_mean": 10.20,
        "neurowise_median": 8.00,
        "baseline_mean": 16.13,
        "baseline_median": 11.00,
        "p_value": 0.029,
    },
    "Final stress score": {
        "neurowise_mean": 0.37,
        "neurowise_median": 0.25,
        "baseline_mean": 0.33,
        "baseline_median": 0.25,
        "mann_whitney_u": 126.5,
        "mw_z": 0.75,
        "mw_r": 0.14,
        "p_value": 0.472,
        "cliffs_delta": 0.12,
    },
}


EXPECTED_TABLE2 = {
    "Paid attention to Stress Bar": (6.27, 1.39, 7.00, 93),
    "Read Interpreter explanations": (6.00, 1.69, 7.00, 87),
    "Adjusted based on Coach": (5.60, 1.64, 6.00, 73),
    "Stress Bar helpful": (6.00, 0.85, 6.00, 93),
    "Interpreter helpful": (6.27, 0.80, 6.00, 100),
    "Coach helpful": (5.93, 0.96, 6.00, 93),
    "Overall NeuroWise helpfulness": (6.60, 0.63, 7.00, 100),
    "Felt overwhelmed by extra feedback": (3.00, 2.17, 2.00, 27),
    "More helpful than generic chatbot": (6.60, 0.74, 7.00, 100),
}


EXPECTED_DEMOGRAPHICS = {
    "Gender: Women": ("9 (60%)", "6 (40%)", "chi-square = 0.53, p = .465"),
    "Gender: Men": ("6 (40%)", "9 (60%)", ""),
    "Contact Frequency: High (>=6/month)": ("6 (40%)", "5 (33%)", "U = 126.5, z = 0.61, r = 0.11, p = .558"),
    "Contact Frequency: Low-Moderate (<6/month)": ("9 (60%)", "10 (67%)", ""),
}


EXPECTED_ADDITIONAL = {
    "age_mean": 31.27,
    "age_sd": 7.14,
    "cronbach_alpha_deficit_pre": 0.84,
    "nw_pre_deficit_mean": 4.77,
    "nw_post_deficit_mean": 4.13,
    "bl_pre_deficit_mean": 4.33,
    "bl_post_deficit_mean": 4.63,
    "ca_flexibility_wilcoxon_W": 9.0,
    "ca_flexibility_wilcoxon_p": 0.026,
}


def close(actual, expected, tol=0.011):
    return abs(float(actual) - float(expected)) <= tol


def check_table1():
    table = pd.read_csv(DATA / "table1_main_outcomes.csv")
    for _, row in table.iterrows():
        expected = EXPECTED_TABLE1[row["outcome"]]
        for key, value in expected.items():
            if not close(row[key], value):
                raise AssertionError(f"Table 1 mismatch for {row['outcome']} / {key}: {row[key]} != {value}")


def check_table2():
    table = pd.read_csv(DATA / "table2_neurowise_ratings.csv")
    for _, row in table.iterrows():
        mean, sd, median, pct = EXPECTED_TABLE2[row["measure"]]
        checks = {
            "mean": mean,
            "sd": sd,
            "median": median,
            "percent_ge_5": pct,
        }
        for key, value in checks.items():
            if not close(row[key], value):
                raise AssertionError(f"Table 2 mismatch for {row['measure']} / {key}: {row[key]} != {value}")


def check_demographics():
    table = pd.read_csv(DATA / "appendix_table_a1_demographics.csv").fillna("")
    for _, row in table.iterrows():
        bl, nw, balance = EXPECTED_DEMOGRAPHICS[row["variable"]]
        if row["baseline"] != bl:
            raise AssertionError(f"Demographics mismatch for {row['variable']} / baseline: {row['baseline']!r} != {bl!r}")
        if row["neurowise"] != nw:
            raise AssertionError(f"Demographics mismatch for {row['variable']} / neurowise: {row['neurowise']!r} != {nw!r}")
        if row["balance_test"] != balance:
            raise AssertionError(f"Demographics mismatch for {row['variable']} / balance_test: {row['balance_test']!r} != {balance!r}")


def check_additional():
    table = pd.read_csv(DATA / "additional_paper_numbers.csv")
    for _, row in table.iterrows():
        stat = row["statistic"]
        if stat not in EXPECTED_ADDITIONAL:
            continue
        expected = EXPECTED_ADDITIONAL[stat]
        # Looser tolerance for age (paper rounds to 1 decimal)
        tol = 0.06 if stat in ("age_mean", "age_sd") else 0.011
        if abs(float(row["value"]) - expected) > tol:
            raise AssertionError(f"Additional-numbers mismatch for {stat}: {row['value']} != {expected}")


def check_validation_summary():
    with open(DATA / "stress_validation_summary.json") as f:
        result = json.load(f)
    analyses = result["analyses"]
    icc = analyses["inter_rater_icc"]
    corr = analyses["algorithm_human_correlation"]
    disc = analyses["discriminant_validity"]

    checks = {
        "icc": (icc["icc"], 0.856),
        "ci_lower": (icc["ci_lower"], 0.774),
        "ci_upper": (icc["ci_upper"], 0.911),
        "pearson_r": (corr["pearson_r"], 0.856),
        "cohens_d": (disc["cohens_d"], 9.329),
    }
    for key, (actual, expected) in checks.items():
        if not close(actual, expected):
            raise AssertionError(f"Validation mismatch for {key}: {actual} != {expected}")


def main():
    check_table1()
    check_table2()
    check_demographics()
    check_additional()
    check_validation_summary()
    print("All public aggregate checks match the manuscript.")


if __name__ == "__main__":
    main()
