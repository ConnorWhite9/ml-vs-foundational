import argparse
from pathlib import Path

import pandas as pd


def load_data(csv_path: Path) -> pd.DataFrame:
    """Load the heart predictions CSV."""
    df = pd.read_csv(csv_path)
    return df


def extract_errors(
    df: pd.DataFrame,
    target_col: str = "label_heart_disease",
    dataset_name: str = "heart",
) -> None:
    """
    Print all rows where each model's prediction is wrong on the test set,
    plus rows where any model is wrong, including all feature columns.

    Parameters
    ----------
    df : pd.DataFrame
        DataFrame containing features, target, split flag, and prediction columns.
    target_col : str
        Name of the target column in df.
    dataset_name : str
        Short name for the dataset (e.g. "heart", "pima") used in output filenames.
    """
    if "is_train" not in df.columns:
        raise ValueError("Expected an 'is_train' column in the CSV.")

    # Restrict to test rows where predictions are defined
    test_df = df[df["is_train"] == 0].copy()

    # Add a stable row identifier from the original index
    test_df = test_df.reset_index().rename(columns={"index": "row_id"})

    model_cols = ["tabpfn_pred", "catboost_pred", "xgboost_pred"]
    for col in model_cols:
        if col not in test_df.columns:
            raise ValueError(f"Expected a '{col}' column in the CSV.")

    # Identify feature columns (everything except target, split flag, and predictions)
    non_feature_cols = {"is_train", target_col, "tabpfn_pred", "catboost_pred", "xgboost_pred"}
    feature_cols = [c for c in test_df.columns if c not in non_feature_cols]

    # Per-model error tables
    tabpfn_errors = test_df[test_df["tabpfn_pred"] != test_df[target_col]]
    catboost_errors = test_df[test_df["catboost_pred"] != test_df[target_col]]
    xgboost_errors = test_df[test_df["xgboost_pred"] != test_df[target_col]]

    # Any-model error table: any model mispredicts the target
    any_model_errors = test_df[
        (test_df["tabpfn_pred"] != test_df[target_col])
        | (test_df["catboost_pred"] != test_df[target_col])
        | (test_df["xgboost_pred"] != test_df[target_col])
    ]

    n_test = len(test_df)
    # ----- 1. Summary: error counts and rates (trend: which model fails most?) -----
    print("\n" + "=" * 60)
    print("1. SUMMARY — Error counts and rates (test set)")
    print("=" * 60)
    print(f"Test set size: {n_test} rows\n")
    for name, err_df in [
        ("TabPFN", tabpfn_errors),
        ("CatBoost", catboost_errors),
        ("XGBoost", xgboost_errors),
    ]:
        n_err = len(err_df)
        pct = (n_err / n_test * 100) if n_test else 0
        print(f"  {name}: {n_err} errors ({pct:.1f}% error rate)")

    # ----- 2. Errors by true label (trend: do errors cluster on one class?) -----
    print("\n" + "=" * 60)
    print("2. ERRORS BY TRUE LABEL (e.g. more errors on disease vs no-disease?)")
    print("=" * 60)
    for name, err_df in [
        ("TabPFN", tabpfn_errors),
        ("CatBoost", catboost_errors),
        ("XGBoost", xgboost_errors),
    ]:
        if err_df.empty:
            print(f"  {name}: no errors")
            continue
        by_label = err_df[target_col].value_counts().sort_index()
        print(f"  {name}: {dict(by_label)}")

    # ----- 3. Disagreement matrix (trend: who’s right when someone’s wrong?) -----
    print("\n" + "=" * 60)
    print("3. DISAGREEMENT MATRIX (who is correct when another is wrong?)")
    print("=" * 60)
    tabpfn_ok = test_df["tabpfn_pred"] == test_df[target_col]
    cat_ok = test_df["catboost_pred"] == test_df[target_col]
    xgb_ok = test_df["xgboost_pred"] == test_df[target_col]
    print("  TabPFN correct & CatBoost wrong:", (tabpfn_ok & ~cat_ok).sum())
    print("  TabPFN correct & XGBoost wrong: ", (tabpfn_ok & ~xgb_ok).sum())
    print("  CatBoost correct & TabPFN wrong:", (cat_ok & ~tabpfn_ok).sum())
    print("  CatBoost correct & XGBoost wrong:", (cat_ok & ~xgb_ok).sum())
    print("  XGBoost correct & TabPFN wrong: ", (xgb_ok & ~tabpfn_ok).sum())
    print("  XGBoost correct & CatBoost wrong:", (xgb_ok & ~cat_ok).sum())

    # ----- 4. Feature summary: error rows vs correct rows (trend: what do errors look like?) -----
    print("\n" + "=" * 60)
    print("4. FEATURE COMPARISON — Mean feature value: error rows vs correct rows")
    print("=" * 60)
    pred_col = {"TabPFN": "tabpfn_pred", "CatBoost": "catboost_pred", "XGBoost": "xgboost_pred"}
    for name, err_df in [
        ("TabPFN", tabpfn_errors),
        ("CatBoost", catboost_errors),
        ("XGBoost", xgboost_errors),
    ]:
        if err_df.empty or not feature_cols:
            continue
        col = pred_col[name]
        correct_df = test_df[test_df[col] == test_df[target_col]]
        err_means = err_df[feature_cols].mean()
        correct_means = correct_df[feature_cols].mean()
        diff = err_means - correct_means
        print(f"\n  [{name}] Mean difference (error − correct); positive = higher in error rows:")
        for c in feature_cols:
            print(f"    {c}: {diff[c]:+.2f}")

    # Compact view (row id + target + predictions)
    compact_cols = ["row_id", target_col, "tabpfn_pred", "catboost_pred", "xgboost_pred"]

    # Detailed view (row id + all features + target + predictions)
    detailed_cols = ["row_id"] + feature_cols + [target_col, "tabpfn_pred", "catboost_pred", "xgboost_pred"]

    # ----- 5. Write error CSVs so you can open in Excel/Sheets and sort/filter -----
    print("\n" + "=" * 60)
    print("5. SAVED ERROR CSVs (open in Excel/Sheets to sort and filter)")
    print("=" * 60)

    # Write errors into a per-dataset subfolder, e.g. heart_errors/, pima_errors/
    base_dir = Path(__file__).resolve().parent
    out_dir = base_dir / f"{dataset_name}_errors"
    out_dir.mkdir(parents=True, exist_ok=True)
    for name, err_df in [
        ("tabpfn", tabpfn_errors),
        ("catboost", catboost_errors),
        ("xgboost", xgboost_errors),
        ("any_model", any_model_errors),
    ]:
        if not err_df.empty:
            path = out_dir / f"{dataset_name}_{name}_errors.csv"
            err_df[detailed_cols].to_csv(path, index=False)
            print(f"  Wrote: {path}")

    print("\n" + "=" * 60)
    print("6. PER-MODEL ERROR ROWS (compact + detailed below)")
    print("=" * 60)

    print("\n=== TabPFN errors (test set) ===")
    print(f"Count: {len(tabpfn_errors)}")
    if not tabpfn_errors.empty:
        print("\n-- Compact view --")
        print(tabpfn_errors[compact_cols].to_string(index=False))
        print("\n-- Detailed view (features included) --")
        print(tabpfn_errors[detailed_cols].to_string(index=False))

    print("\n=== CatBoost errors (test set) ===")
    print(f"Count: {len(catboost_errors)}")
    if not catboost_errors.empty:
        print("\n-- Compact view --")
        print(catboost_errors[compact_cols].to_string(index=False))
        print("\n-- Detailed view (features included) --")
        print(catboost_errors[detailed_cols].to_string(index=False))

    print("\n=== XGBoost errors (test set) ===")
    print(f"Count: {len(xgboost_errors)}")
    if not xgboost_errors.empty:
        print("\n-- Compact view --")
        print(xgboost_errors[compact_cols].to_string(index=False))
        print("\n-- Detailed view (features included) --")
        print(xgboost_errors[detailed_cols].to_string(index=False))

    print("\n=== Any-model errors (test set) ===")
    print(f"Count: {len(any_model_errors)}")
    if not any_model_errors.empty:
        print("\n-- Compact view --")
        print(any_model_errors[compact_cols].to_string(index=False))
        print("\n-- Detailed view (features included) --")
        print(any_model_errors[detailed_cols].to_string(index=False))


def main() -> None:
    parser = argparse.ArgumentParser(
        description=(
            "Extract and list all heart-dataset rows where predictions "
            "are incorrect for TabPFN, CatBoost, XGBoost."
        )
    )
    parser.add_argument(
        "--csv-path",
        type=Path,
        default=Path(__file__).resolve().parent.parent / "heart_predictions.csv",
        help="Path to heart_predictions.csv (default: ../heart_predictions.csv relative to this script).",
    )
    args = parser.parse_args()

    df = load_data(args.csv_path)
    extract_errors(df, target_col="label_heart_disease", dataset_name="heart")


if __name__ == "__main__":
    main()

