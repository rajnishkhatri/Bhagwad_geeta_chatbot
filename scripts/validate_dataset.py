#!/usr/bin/env python3
"""Script to validate Bhagavad Gita dataset completeness and quality."""

import logging
import sys
from pathlib import Path

from bhagavad_gita_chatbot.data.parser import DataValidator, GitaDataParser

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)


def print_section(title: str) -> None:
    """Print a formatted section header."""
    print("\n" + "=" * 80)
    print(f"  {title}")
    print("=" * 80)


def print_issues(issues: list[str], category: str) -> None:
    """Print validation issues."""
    if issues:
        print(f"\n❌ {category} Issues ({len(issues)} found):")
        for issue in issues:
            print(f"  - {issue}")
    else:
        print(f"\n✅ {category}: All checks passed!")


def main() -> int:
    """Main validation function."""
    print_section("Bhagavad Gita Dataset Validation")

    # Get data path
    data_path = Path("./Gita/Bhagwat-Gita-Infinity")

    if not data_path.exists():
        logger.error(f"Data path not found: {data_path}")
        return 1

    print(f"\nData path: {data_path.absolute()}")

    # Initialize parser and validator
    parser = GitaDataParser(data_path=data_path)
    validator = DataValidator()

    # Load all data
    print("\n📖 Loading dataset...")
    verses = parser.load_all_verses()
    chapters = parser.load_all_chapters()

    print(f"  Loaded {len(verses)} verses")
    print(f"  Loaded {len(chapters)} chapters")

    # Run validation
    print_section("Running Validation Checks")

    results = validator.validate_all(verses, chapters)

    # Print results
    print_issues(results["completeness"], "Completeness")
    print_issues(results["chapter_metadata"], "Chapter Metadata")

    # Print structure issues summary (can be verbose)
    structure_issues = results["structure"]
    if structure_issues:
        print(f"\n⚠️  Structure Issues ({len(structure_issues)} found)")
        # Group by type
        empty_slok = [i for i in structure_issues if "Empty slok" in i]
        empty_trans = [i for i in structure_issues if "Empty transliteration" in i]
        no_commentary = [i for i in structure_issues if "No commentaries" in i]
        no_content = [i for i in structure_issues if "No content available" in i]

        if empty_slok:
            print(f"  - {len(empty_slok)} verses with empty slok text")
        if empty_trans:
            print(f"  - {len(empty_trans)} verses with empty transliteration")
        if no_commentary:
            print(f"  - {len(no_commentary)} verses with no commentaries")
        if no_content:
            print(f"  - {len(no_content)} commentary entries with no content")
    else:
        print("\n✅ Structure: All checks passed!")

    # Summary statistics
    print_section("Dataset Statistics")

    total_commentaries = sum(len(v.commentaries) for v in verses)
    avg_commentaries = total_commentaries / len(verses) if verses else 0

    print(f"\nVerses:")
    print(f"  Total verses: {len(verses)}")
    print(f"  Expected verses: {sum(validator.EXPECTED_VERSE_COUNTS.values())}")
    print(f"  Chapters: {len(chapters)} / 18")

    print(f"\nCommentaries:")
    print(f"  Total commentary entries: {total_commentaries}")
    print(f"  Average commentaries per verse: {avg_commentaries:.2f}")

    # Get unique authors
    all_authors = set()
    for verse in verses:
        all_authors.update(verse.get_all_authors())

    print(f"  Unique authors found: {len(all_authors)}")

    # Show author distribution
    print("\nKnown Authors:")
    for author in sorted(all_authors):
        verse_count = sum(1 for v in verses if author in v.get_all_authors())
        print(f"  - {author}: {verse_count} verses")

    # Overall status
    print_section("Validation Summary")

    total_issues = sum(len(issues) for issues in results.values())

    if total_issues == 0:
        print("\n✅ Dataset validation PASSED! All checks successful.")
        return 0
    else:
        print(f"\n⚠️  Dataset validation completed with {total_issues} issues found.")
        print("    Review the issues above for details.")
        return 0  # Return 0 even with issues for now (warnings, not errors)


if __name__ == "__main__":
    sys.exit(main())
