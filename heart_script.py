import argparse
from pathlib import Path

from data_display import load_data, extract_errors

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