#!/usr/bin/env python3
"""Check verse numbering in the dataset."""

from pathlib import Path
from bhagavad_gita_chatbot.data.parser import GitaDataParser

parser = GitaDataParser("./Gita/Bhagwat-Gita-Infinity")
verses = parser.load_all_verses()

# Group by chapter
verses_by_chapter = {}
for verse in verses:
    if verse.chapter not in verses_by_chapter:
        verses_by_chapter[verse.chapter] = []
    verses_by_chapter[verse.chapter].append(verse.verse)

# Check each chapter
print("Verse numbering analysis:")
print("=" * 60)

for chapter in sorted(verses_by_chapter.keys()):
    verse_nums = sorted(verses_by_chapter[chapter])
    print(f"\nChapter {chapter}:")
    print(f"  Count: {len(verse_nums)}")
    print(f"  Range: {verse_nums[0]} to {verse_nums[-1]}")

    # Check for verse 0
    if 0 in verse_nums:
        print(f"  ⚠️  Has verse 0!")

    # Check for gaps
    expected = list(range(verse_nums[0], verse_nums[-1] + 1))
    missing = set(expected) - set(verse_nums)
    if missing:
        print(f"  ⚠️  Missing verses: {sorted(missing)}")

    # Check for duplicates
    if len(verse_nums) != len(set(verse_nums)):
        print(f"  ⚠️  Has duplicate verse numbers!")

# Total
print("\n" + "=" * 60)
print(f"Total verses: {len(verses)}")
print(f"Total unique (chapter, verse) combinations: {len(set((v.chapter, v.verse) for v in verses))}")
