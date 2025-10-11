"""Validate generated Q&A datasets against verse ground truth.

This script:
1. Loads each dataset split (validation/test/langsmith)
2. Validates each pair against Bhagwat-Gita-Infinity verse dataset
3. Generates comprehensive validation reports
"""

from pathlib import Path

from bhagavad_gita_chatbot.data.parser import GitaDataParser
from bhagavad_gita_chatbot.evaluation.dataset_manager import DatasetManager
from bhagavad_gita_chatbot.evaluation.ground_truth_validator import GroundTruthValidator


def validate_language_datasets(language: str, language_name: str, manager: DatasetManager, validator: GroundTruthValidator):
    """Validate all splits for a language."""
    print(f"\n{'='*70}")
    print(f"Validating {language_name} Datasets")
    print(f"{'='*70}")

    splits = ["validation", "test", "langsmith"]
    reports = {}

    for split in splits:
        print(f"\n{split.upper()} Split:")
        print("-" * 40)

        # Load dataset
        dataset = manager.load_dataset(language=language, split=split)
        print(f"Loaded {dataset.total_pairs} pairs")

        # Validate
        print("Running ground truth validation...")
        report = validator.validate_dataset(dataset)

        # Display results
        print(f"\nResults:")
        print(f"  Total pairs:     {report.total_pairs}")
        print(f"  Valid pairs:     {report.valid_pairs} ({report.validation_rate:.1%})")
        print(f"  Invalid pairs:   {report.invalid_pairs}")
        print(f"  Flagged pairs:   {len(report.flagged_pairs)}")

        print(f"\nStatistics:")
        print(f"  Verse existence: {report.statistics['verse_existence_rate']:.1%}")
        print(f"  Avg grounding:   {report.statistics['average_grounding_score']:.3f}")
        print(f"  Avg confidence:  {report.statistics['average_confidence']:.3f}")

        if report.issues_by_type:
            print(f"\nIssues by type:")
            for issue, count in sorted(report.issues_by_type.items(), key=lambda x: -x[1]):
                print(f"  {issue:20s}: {count:4d}")

        if report.flagged_pairs:
            print(f"\nSample flagged pairs (first 3):")
            for i, pair in enumerate(report.flagged_pairs[:3], 1):
                print(f"\n  {i}. Verse {pair['verse_id']} (confidence: {pair['confidence']:.2f})")
                print(f"     Question: {pair['question']}")
                print(f"     Issues: {', '.join(pair['issues'])}")

        reports[split] = report

    return reports


def main():
    """Main execution function."""
    print("=" * 70)
    print("Q&A Dataset Ground Truth Validation")
    print("=" * 70)

    # Initialize components
    dataset_dir = Path("outputs/qa_datasets")
    verse_dir = Path("Gita/Bhagwat-Gita-Infinity")

    print(f"\nDataset directory: {dataset_dir}")
    print(f"Verse directory:   {verse_dir}")

    manager = DatasetManager(dataset_dir)
    verse_parser = GitaDataParser(data_path=verse_dir)
    validator = GroundTruthValidator(verse_parser)

    # Validate each language
    languages = [
        ("en", "English"),
        ("hi", "Hindi"),
        ("gu", "Gujarati"),
    ]

    all_reports = {}
    for lang_code, lang_name in languages:
        try:
            reports = validate_language_datasets(lang_code, lang_name, manager, validator)
            all_reports[lang_code] = reports
        except Exception as e:
            print(f"\n✗ Error validating {lang_name}: {e}")
            continue

    # Summary
    print("\n" + "=" * 70)
    print("Validation Summary")
    print("=" * 70)

    for lang_code, lang_name in languages:
        if lang_code not in all_reports:
            continue

        print(f"\n{lang_name}:")
        reports = all_reports[lang_code]

        for split, report in reports.items():
            validity = report.validation_rate * 100
            confidence = report.statistics["average_confidence"] * 100
            print(f"  {split:12s}: {validity:5.1f}% valid, {confidence:5.1f}% avg confidence")

    print("\n" + "=" * 70)
    print("✓ Validation complete!")
    print("=" * 70)


if __name__ == "__main__":
    main()
