"""Explainable MPLADS risk screening engine.
"""
Karnataka MPLADS - Explainable Risk Engine
Compatible with app.py calling run_risk_engine(data).

Risk scores are indicators for human review, not proof of fraud.
"""

import numpy as np
import pandas as pd


def _get_numeric(df, column):
    """Safely convert a column to non-negative numeric values."""
    if column not in df.columns:
        return pd.Series(0.0, index=range(len(df)))

    return (
        pd.to_numeric(df[column], errors="coerce")
        .fillna(0)
        .clip(lower=0)
        .reset_index(drop=True)
    )


def _get_text(df, column):
    """Safely return normalised text."""
    if column not in df.columns:
        return pd.Series([""] * len(df))

    return (
        df[column]
        .fillna("")
        .astype(str)
        .str.lower()
        .str.replace(r"[^a-z0-9 ]+", " ", regex=True)
        .str.replace(r"\s+", " ", regex=True)
        .str.strip()
        .reset_index(drop=True)
    )


def run_risk_engine(data):
    """
    Analyse MPLADS project records and return:
    RISK_SCORE, RISK_LEVEL, RISK_EVIDENCE,
    ML_ANOMALY_SCORE and ML_ANOMALY_FLAG.
    """

    if not isinstance(data, pd.DataFrame):
        raise TypeError("Risk engine requires a pandas DataFrame.")

    # Reset index to avoid duplicate-index calculation errors.
    d = data.copy().reset_index(drop=True)
    n = len(d)

    d["RISK_SCORE"] = 0
    d["RISK_LEVEL"] = "Low"
    d["RISK_EVIDENCE"] = "No high-priority indicator detected"
    d["ML_ANOMALY_SCORE"] = np.nan
    d["ML_ANOMALY_FLAG"] = False

    if n == 0:
        d.attrs["ml_model_used"] = False
        return d

    scores = np.zeros(n, dtype=float)
    evidence = [[] for _ in range(n)]

    # -------------------------------------------------
    # 1. UNUSUALLY HIGH PROJECT COST
    # -------------------------------------------------

    amount_column = next(
        (
            c for c in
            ["SANCTION_AMOUNT", "SANCTIONED_VALUE",
             "RECOMMENDED_AMOUNT", "RECOMMENDED_VALUE"]
            if c in d.columns
        ),
        None
    )

    if amount_column:
        amounts = _get_numeric(d, amount_column)

        if "WORK_CATEGORY" in d.columns:
            categories = (
                d["WORK_CATEGORY"]
                .fillna("Unknown")
                .astype(str)
                .reset_index(drop=True)
            )
        else:
            categories = pd.Series(["All"] * n)

        for category in categories.unique():
            positions = np.flatnonzero(
                categories.to_numpy() == category
            )

            values = amounts.iloc[positions]
            valid = values[values > 0]

            if len(valid) < 8:
                continue

            q1 = valid.quantile(0.25)
            q3 = valid.quantile(0.75)
            iqr = q3 - q1

            threshold = (
                q3 + 1.5 * iqr
                if iqr > 0
                else max(q3 * 3, 1)
            )

            for position in positions:
                if amounts.iloc[position] > threshold:
                    scores[position] += 25
                    evidence[position].append(
                        "Project cost is unusually high "
                        "compared with its work category"
                    )

    # -------------------------------------------------
    # 2. POSSIBLE DUPLICATE PROJECT DESCRIPTIONS
    # -------------------------------------------------

    descriptions = _get_text(d, "WORK_DESCRIPTION")
    constituencies = _get_text(d, "CONSTITUENCY")

    duplicate_keys = (
        constituencies + "|" + descriptions
    )

    duplicate_flags = (
        descriptions.ne("")
        & duplicate_keys.duplicated(keep=False)
    )

    for position, flag in enumerate(duplicate_flags):
        if flag:
            scores[position] += 30
            evidence[position].append(
                "Repeated project description "
                "within the same constituency"
            )

    # -------------------------------------------------
    # 3. FINANCIAL UTILISATION CHECK
    # -------------------------------------------------

    sanctioned = _get_numeric(d, "SANCTION_AMOUNT")

    actual_column = next(
        (
            c for c in
            ["ACTUAL_AMOUNT", "SPENT_VALUE", "EXPENDITURE"]
            if c in d.columns
        ),
        None
    )

    actual = (
        _get_numeric(d, actual_column)
        if actual_column
        else pd.Series(0.0, index=range(n))
    )

    completed = (
        d["IS_COMPLETED"].fillna(False).astype(bool).reset_index(drop=True)
        if "IS_COMPLETED" in d.columns
        else pd.Series(False, index=range(n))
    )

    for position in range(n):
        sanction_value = sanctioned.iloc[position]
        actual_value = actual.iloc[position]

        if sanction_value > 0 and actual_value > 0:
            utilisation = actual_value / sanction_value * 100

            if utilisation > 110:
                scores[position] += 25
                evidence[position].append(
                    "Recorded expenditure exceeds "
                    "sanctioned amount by more than 10%"
                )

            elif utilisation < 20 and completed.iloc[position]:
                scores[position] += 15
                evidence[position].append(
                    "Completed project has unusually "
                    "low recorded expenditure"
                )

    # -------------------------------------------------
    # 4. OLD NON-COMPLETED PROJECT RECORDS
    # -------------------------------------------------

    date_column = next(
        (
            c for c in
            ["SANCTION_DATE", "RECOMMENDATION_DATE"]
            if c in d.columns
        ),
        None
    )

    stage_column = (
        "PROJECT_STAGE"
        if "PROJECT_STAGE" in d.columns
        else "WORK_STAGE"
        if "WORK_STAGE" in d.columns
        else None
    )

    if date_column and stage_column:
        dates = pd.to_datetime(
            d[date_column],
            errors="coerce",
            dayfirst=True
        )

        stages = (
            d[stage_column]
            .fillna("")
            .astype(str)
            .str.lower()
            .reset_index(drop=True)
        )

        age_days = (
            pd.Timestamp.today().normalize() - dates
        ).dt.days.reset_index(drop=True)

        for position in range(n):
            if (
                stages.iloc[position] != "completed"
                and pd.notna(age_days.iloc[position])
                and age_days.iloc[position] > 365
            ):
                scores[position] += 15
                evidence[position].append(
                    "Non-completed project record "
                    "is more than 12 months old"
                )

    # -------------------------------------------------
    # 5. OPTIONAL MACHINE LEARNING ANOMALY DETECTION
    # -------------------------------------------------

    ml_used = False

    numeric = pd.DataFrame(index=range(n))

    for column in [
        "RECOMMENDED_AMOUNT",
        "SANCTION_AMOUNT",
        "ACTUAL_AMOUNT",
        "SPENT_VALUE"
    ]:
        if column in d.columns:
            numeric[column] = np.log1p(
                _get_numeric(d, column)
            )

    for column, feature_name in [
        ("WORK_CATEGORY", "CATEGORY_FREQUENCY"),
        ("CONSTITUENCY", "CONSTITUENCY_FREQUENCY")
    ]:
        if column in d.columns:
            values = (
                d[column]
                .fillna("Unknown")
                .astype(str)
                .reset_index(drop=True)
            )

            numeric[feature_name] = (
                values.map(values.value_counts()).astype(float)
            )

    numeric = numeric.replace(
        [np.inf, -np.inf], np.nan
    ).fillna(0)

    if (
        n >= 30
        and numeric.shape[1] >= 2
        and numeric.nunique().gt(1).sum() >= 2
    ):
        try:
            from sklearn.ensemble import IsolationForest

            model = IsolationForest(
                n_estimators=100,
                contamination="auto",
                random_state=42
            )

            model.fit(numeric)

            raw_scores = -model.decision_function(numeric)

            low = float(np.min(raw_scores))
            high = float(np.max(raw_scores))

            if high > low:
                normalised = (
                    (raw_scores - low)
                    / (high - low)
                ) * 100
            else:
                normalised = np.zeros(n)

            d["ML_ANOMALY_SCORE"] = np.round(
                normalised, 1
            )

            threshold = float(
                np.quantile(normalised, 0.95)
            )

            flags = normalised >= threshold

            d["ML_ANOMALY_FLAG"] = flags

            for position, flag in enumerate(flags):
                if flag:
                    scores[position] += 15
                    evidence[position].append(
                        "Machine learning model identified "
                        "an unusual numeric project profile"
                    )

            ml_used = True

        except ImportError:
            ml_used = False

        except Exception:
            ml_used = False

    # -------------------------------------------------
    # 6. FINAL RISK CLASSIFICATION
    # -------------------------------------------------

    scores = np.clip(scores, 0, 100)

    d["RISK_SCORE"] = np.round(scores).astype(int)

    d["RISK_LEVEL"] = np.select(
        [
            scores >= 60,
            scores >= 30
        ],
        [
            "High",
            "Medium"
        ],
        default="Low"
    )

    d["RISK_EVIDENCE"] = [
        "; ".join(items)
        if items
        else "No high-priority indicator detected"
        for items in evidence
    ]

    d.attrs["ml_model_used"] = ml_used

    return d
Uses Isolation Forest (unsupervised) when scikit-learn is installed, plus
transparent evidence flags. Outputs are prioritisation signals, never proof
of fraud or misconduct.
"""
from __future__ import annotations
import re
import numpy as np
import pandas as pd


def _numeric(df: pd.DataFrame, col: str) -> pd.Series:
    if col not in df.columns:
        return pd.Series(0.0, index=df.index)
    return pd.to_numeric(df[col], errors="coerce").fillna(0.0).clip(lower=0)


def _text(series: pd.Series) -> pd.Series:
    return (series.fillna("").astype(str).str.lower()
            .str.replace(r"[^a-z0-9 ]+", " ", regex=True)
            .str.replace(r"\s+", " ", regex=True).str.strip())


def run_risk_engine(data: pd.DataFrame) -> pd.DataFrame:
    """Return a copy with risk score, level, evidence and optional ML score."""
    d = data.copy()
    n = len(d)
    d["RISK_SCORE"] = 0.0
    d["RISK_LEVEL"] = "Low"
    d["RISK_EVIDENCE"] = "No high-priority indicator found by enabled checks"
    d["ML_ANOMALY_SCORE"] = np.nan
    d["ML_ANOMALY_FLAG"] = False
    if n == 0:
        return d

    evidence = [[] for _ in range(n)]
    score = np.zeros(n, dtype=float)

    # 1) Cost outlier within work category (IQR rule)
    amount_col = next((c for c in ["SANCTION_AMOUNT", "RECOMMENDED_AMOUNT"] if c in d), None)
    if amount_col:
        amount = _numeric(d, amount_col)
        group_col = "WORK_CATEGORY" if "WORK_CATEGORY" in d else None
        groups = d[group_col].fillna("Unknown").astype(str) if group_col else pd.Series("All", index=d.index)
        for _, idx in groups.groupby(groups).groups.items():
            vals = amount.loc[idx]
            valid = vals[vals > 0]
            if len(valid) < 8:
                continue
            q1, q3 = valid.quantile(.25), valid.quantile(.75)
            iqr = q3 - q1
            # Constant-heavy groups are common in public works exports; use a
            # conservative 3x-median fallback when IQR collapses to zero.
            threshold = q3 + 1.5 * iqr if iqr > 0 else max(q3 * 3.0, 1.0)
            mask = vals > threshold
            for ix in vals.index[mask]:
                score[d.index.get_loc(ix)] += 25
                evidence[d.index.get_loc(ix)].append("High project cost versus same-category IQR")

    # 2) Potential duplicate project descriptions (exact normalised match)
    if "WORK_DESCRIPTION" in d:
        desc = _text(d["WORK_DESCRIPTION"])
        con = d.get("CONSTITUENCY", pd.Series("", index=d.index)).fillna("").astype(str).str.lower()
        keys = con + "|" + desc
        dup = desc.ne("") & keys.duplicated(keep=False)
        for pos, flag in enumerate(dup.to_numpy()):
            if flag:
                score[pos] += 30
                evidence[pos].append("Repeated work description in same constituency")

    # 3) Amount progression / utilization concerns
    sanction = _numeric(d, "SANCTION_AMOUNT")
    actual = _numeric(d, "ACTUAL_AMOUNT")
    has_both = (sanction > 0) & (actual > 0)
    utilization = pd.Series(np.nan, index=d.index)
    utilization.loc[has_both] = actual.loc[has_both] / sanction.loc[has_both] * 100
    for pos, val in enumerate(utilization.to_numpy()):
        if np.isfinite(val) and val > 110:
            score[pos] += 25
            evidence[pos].append("Actual amount exceeds sanction by more than 10%")
        elif np.isfinite(val) and val < 20 and bool(d.iloc[pos].get("IS_COMPLETED", False)):
            score[pos] += 15
            evidence[pos].append("Completed-stage record has unusually low recorded utilization")

    # 4) Long-pending lifecycle records
    stage = d.get("PROJECT_STAGE", pd.Series("Unknown", index=d.index)).fillna("Unknown").astype(str)
    date_col = next((c for c in ["SANCTION_DATE", "RECOMMENDATION_DATE"] if c in d), None)
    if date_col:
        dates = pd.to_datetime(d[date_col], errors="coerce", dayfirst=True)
        age = (pd.Timestamp.today().normalize() - dates).dt.days
        pending = stage.ne("Completed") & dates.notna() & age.gt(365)
        for pos, flag in enumerate(pending.to_numpy()):
            if flag:
                score[pos] += 15
                evidence[pos].append("Non-completed work record is over 12 months old")

    # 5) Unsupervised Isolation Forest on numeric project features
    ml_used = False
    numeric = pd.DataFrame(index=d.index)
    for col in ["RECOMMENDED_AMOUNT", "SANCTION_AMOUNT", "ACTUAL_AMOUNT", "Total_Amt"]:
        if col in d:
            numeric[col] = np.log1p(_numeric(d, col))
    if "WORK_CATEGORY" in d:
        numeric["CATEGORY_FREQUENCY"] = d["WORK_CATEGORY"].fillna("Unknown").map(d["WORK_CATEGORY"].fillna("Unknown").value_counts()).astype(float)
    if "CONSTITUENCY" in d:
        numeric["CONSTITUENCY_FREQUENCY"] = d["CONSTITUENCY"].fillna("Unknown").map(d["CONSTITUENCY"].fillna("Unknown").value_counts()).astype(float)
    numeric = numeric.replace([np.inf, -np.inf], np.nan).fillna(0)
    if n >= 30 and numeric.shape[1] >= 2 and numeric.nunique().gt(1).sum() >= 2:
        try:
            from sklearn.ensemble import IsolationForest
            model = IsolationForest(n_estimators=150, contamination="auto", random_state=42)
            model.fit(numeric)
            raw = -model.decision_function(numeric)
            lo, hi = float(np.min(raw)), float(np.max(raw))
            norm = (raw - lo) / (hi - lo) * 100 if hi > lo else np.zeros(n)
            d["ML_ANOMALY_SCORE"] = np.round(norm, 1)
            threshold = float(np.quantile(norm, .95))
            flags = norm >= threshold
            d["ML_ANOMALY_FLAG"] = flags
            for pos, flag in enumerate(flags):
                if flag:
                    score[pos] += 15
                    evidence[pos].append("Unsupervised Isolation Forest identifies an unusual numeric profile")
            ml_used = True
        except Exception:
            pass

    d["RISK_SCORE"] = np.clip(score, 0, 100).round(0).astype(int)
    d["RISK_LEVEL"] = np.select([d["RISK_SCORE"] >= 60, d["RISK_SCORE"] >= 30], ["High", "Medium"], default="Low")
    d["RISK_EVIDENCE"] = ["; ".join(x) if x else "No high-priority indicator found by enabled checks" for x in evidence]
    d.attrs["ml_model_used"] = ml_used
    return d
