"""Example: Stratified Testing for Bhagavad Gita Chatbot

Demonstrates how to create stratified test sets that maintain
proportional representation across different categories.
"""

import random
from collections import defaultdict
from typing import Dict, List


def create_stratified_verse_test_set(
    verses: List[Dict], 
    test_size: float = 0.2,
    stratify_by: str = "chapter"
) -> tuple[List[Dict], List[Dict]]:
    """
    Create stratified train/test split for verses.
    
    Args:
        verses: List of verse dictionaries
        test_size: Proportion of verses for testing (0.0 to 1.0)
        stratify_by: Field to stratify by ('chapter', 'length', 'theme')
    
    Returns:
        (train_verses, test_verses) maintaining stratification
    """
    # Group verses by stratification key
    groups = defaultdict(list)
    for verse in verses:
        key = verse.get(stratify_by)
        groups[key].append(verse)
    
    train_verses = []
    test_verses = []
    
    # Sample proportionally from each group
    for group_key, group_verses in groups.items():
        # Calculate test size for this group
        n_test = int(len(group_verses) * test_size)
        n_test = max(1, n_test)  # At least 1 test case per group
        
        # Shuffle and split
        shuffled = group_verses.copy()
        random.shuffle(shuffled)
        
        test_verses.extend(shuffled[:n_test])
        train_verses.extend(shuffled[n_test:])
    
    return train_verses, test_verses


def demonstrate_stratified_vs_random():
    """Compare stratified vs random sampling."""
    
    # Simulate Bhagavad Gita verse distribution
    all_verses = []
    chapter_sizes = {
        1: 47, 2: 72, 3: 43, 4: 42, 5: 29, 6: 47,
        7: 30, 8: 28, 9: 34, 10: 42, 11: 55, 12: 20,
        13: 35, 14: 27, 15: 20, 16: 24, 17: 28, 18: 78
    }
    
    for chapter, count in chapter_sizes.items():
        for verse_num in range(1, count + 1):
            all_verses.append({
                "id": f"BG{chapter}.{verse_num}",
                "chapter": chapter,
                "verse": verse_num,
                "text": f"Verse {chapter}.{verse_num}"
            })
    
    total_verses = len(all_verses)
    print(f"Total verses: {total_verses}")
    print(f"Chapters: {len(chapter_sizes)}\n")
    
    # Original distribution
    print("=" * 70)
    print("ORIGINAL DISTRIBUTION")
    print("=" * 70)
    for chapter, count in sorted(chapter_sizes.items())[:5]:
        percentage = (count / total_verses) * 100
        print(f"Chapter {chapter:2d}: {count:3d} verses ({percentage:5.2f}%)")
    print("...\n")
    
    # Random sampling
    print("=" * 70)
    print("RANDOM SAMPLING (100 test verses)")
    print("=" * 70)
    random_sample = random.sample(all_verses, 100)
    random_dist = defaultdict(int)
    for verse in random_sample:
        random_dist[verse["chapter"]] += 1
    
    for chapter in sorted(list(chapter_sizes.keys()))[:5]:
        count = random_dist[chapter]
        percentage = (count / 100) * 100
        expected = (chapter_sizes[chapter] / total_verses) * 100
        diff = percentage - expected
        print(f"Chapter {chapter:2d}: {count:2d} verses ({percentage:5.2f}%) "
              f"[Expected: {expected:5.2f}%, Diff: {diff:+5.2f}%]")
    print("...\n")
    
    # Stratified sampling
    print("=" * 70)
    print("STRATIFIED SAMPLING (100 test verses)")
    print("=" * 70)
    _, test_verses = create_stratified_verse_test_set(
        all_verses, 
        test_size=100/total_verses,
        stratify_by="chapter"
    )
    
    stratified_dist = defaultdict(int)
    for verse in test_verses:
        stratified_dist[verse["chapter"]] += 1
    
    for chapter in sorted(list(chapter_sizes.keys()))[:5]:
        count = stratified_dist[chapter]
        percentage = (count / len(test_verses)) * 100
        expected = (chapter_sizes[chapter] / total_verses) * 100
        diff = percentage - expected
        print(f"Chapter {chapter:2d}: {count:2d} verses ({percentage:5.2f}%) "
              f"[Expected: {expected:5.2f}%, Diff: {diff:+5.2f}%]")
    print("...")
    
    # Calculate variance from expected distribution
    print("\n" + "=" * 70)
    print("VARIANCE ANALYSIS")
    print("=" * 70)
    
    random_variance = sum(
        abs((random_dist[ch] / 100) - (chapter_sizes[ch] / total_verses))
        for ch in chapter_sizes
    )
    
    stratified_variance = sum(
        abs((stratified_dist[ch] / len(test_verses)) - 
            (chapter_sizes[ch] / total_verses))
        for ch in chapter_sizes
    )
    
    print(f"Random sampling variance:     {random_variance:.4f}")
    print(f"Stratified sampling variance: {stratified_variance:.4f}")
    print(f"Improvement: {((random_variance - stratified_variance) / random_variance * 100):.1f}%")


def stratify_by_multiple_criteria():
    """Example: Stratify by multiple criteria (chapter + verse length)."""
    
    print("\n" + "=" * 70)
    print("MULTI-CRITERIA STRATIFICATION")
    print("=" * 70)
    
    # Simulate verses with multiple attributes
    verses = []
    for chapter in range(1, 19):
        for verse_num in range(1, 20):
            length = random.choice(["short", "medium", "long"])
            verses.append({
                "id": f"BG{chapter}.{verse_num}",
                "chapter": chapter,
                "verse": verse_num,
                "length": length,
                "text": f"Verse {chapter}.{verse_num}"
            })
    
    # Create stratification key combining chapter and length
    for verse in verses:
        verse["strata"] = f"ch{verse['chapter']}_{verse['length']}"
    
    train, test = create_stratified_verse_test_set(
        verses,
        test_size=0.15,
        stratify_by="strata"
    )
    
    print(f"Total verses: {len(verses)}")
    print(f"Train set: {len(train)} verses")
    print(f"Test set: {len(test)} verses")
    print("\nTest set distribution by length:")
    
    test_lengths = defaultdict(int)
    for verse in test:
        test_lengths[verse["length"]] += 1
    
    for length, count in test_lengths.items():
        print(f"  {length:8s}: {count:3d} verses ({count/len(test)*100:5.2f}%)")


if __name__ == "__main__":
    random.seed(42)  # For reproducibility
    
    print("\n" + "=" * 70)
    print("STRATIFIED TESTING DEMONSTRATION")
    print("Bhagavad Gita Chatbot - Verse Test Set Creation")
    print("=" * 70 + "\n")
    
    demonstrate_stratified_vs_random()
    stratify_by_multiple_criteria()
    
    print("\n" + "=" * 70)
    print("KEY TAKEAWAYS")
    print("=" * 70)
    print("""
1. ✅ Stratified sampling maintains proportional representation
2. ✅ Ensures all chapters/categories are tested fairly
3. ✅ Reduces variance in evaluation metrics
4. ✅ Particularly important for imbalanced datasets
5. ✅ Can stratify by multiple criteria simultaneously

Use stratified testing when:
- Dataset has distinct categories/classes
- Some categories are underrepresented
- Fair evaluation across all groups is critical
- You want reproducible, reliable test results
""")


