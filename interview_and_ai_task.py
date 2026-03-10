"""
Day-10 AM  —  Part C: Interview Ready  +  Part D: AI-Augmented Task
"""

from collections import defaultdict
from typing import Optional


# ══════════════════════════════════════════════════════
# PART C — Q2 CODING:  group_anagrams
# ══════════════════════════════════════════════════════

def group_anagrams(words: list[str]) -> dict[str, list[str]]:
    """Group a list of words by their anagram signature.

    Two words are anagrams if they share the same characters
    (same frequency). The canonical key is the sorted characters
    joined as a string.

    Args:
        words: List of lowercase alphabetic strings to group.

    Returns:
        Dict mapping each anagram key to the list of matching words.
        Returns empty dict for empty input.

    Example:
        >>> group_anagrams(['eat', 'tea', 'tan', 'ate', 'nat', 'bat'])
        {'aet': ['eat', 'tea', 'ate'], 'ant': ['tan', 'nat'], 'abt': ['bat']}
    """
    if not words:
        return {}

    groups: defaultdict[str, list[str]] = defaultdict(list)
    for word in words:
        key = "".join(sorted(word.lower()))
        groups[key].append(word)

    return dict(groups)


# ══════════════════════════════════════════════════════
# PART C — Q3 DEBUG:  char_freq  (bugs fixed)
# ══════════════════════════════════════════════════════

def char_freq(text: str) -> list[tuple[str, int]]:
    """Count character frequencies and return sorted (char, count) pairs.

    Fixed bugs:
        Bug 1 — KeyError on first occurrence: used dict.get(char, 0)+1
                instead of freq[char] += 1 which crashes on new keys.
        Bug 2 — Returned only keys: now returns list of (char, count)
                tuples so callers can access both pieces of information.

    Args:
        text: Input string to analyse.

    Returns:
        List of (character, count) tuples sorted by count descending.
        Returns empty list for empty input.

    Example:
        >>> char_freq("hello")
        [('l', 2), ('h', 1), ('e', 1), ('o', 1)]
    """
    if not text:
        return []

    freq: dict[str, int] = {}
    for char in text:
        freq[char] = freq.get(char, 0) + 1      # Fix 1: safe default via .get()

    sorted_freq = sorted(freq.items(), key=lambda x: x[1], reverse=True)
    return sorted_freq                           # Fix 2: return (key, count) pairs


# ══════════════════════════════════════════════════════
# PART D — AI-AUGMENTED TASK
# Prompt sent to Claude/ChatGPT:
#   "Write a Python function that takes two dictionaries representing
#    student grades from two different semesters and produces a merged
#    report showing: combined GPA, grade trend (improving/declining/stable),
#    and subjects common to both semesters.
#    Use defaultdict and dict comprehension."
#
# ── AI OUTPUT (pasted verbatim) ──────────────────────
# def merge_semester_reports(sem1: dict, sem2: dict) -> dict:
#     from collections import defaultdict
#     all_subjects = defaultdict(list)
#     for subject, grade in sem1.items():
#         all_subjects[subject].append(grade)
#     for subject, grade in sem2.items():
#         all_subjects[subject].append(grade)
#     combined_gpa = sum(
#         sum(grades) / len(grades) for grades in all_subjects.values()
#     ) / len(all_subjects)
#     sem1_gpa = sum(sem1.values()) / len(sem1)
#     sem2_gpa = sum(sem2.values()) / len(sem2)
#     trend = "improving" if sem2_gpa > sem1_gpa else (
#             "declining" if sem2_gpa < sem1_gpa else "stable")
#     common_subjects = {s: all_subjects[s] for s in sem1 if s in sem2}
#     return {"combined_gpa": combined_gpa, "trend": trend,
#             "common_subjects": common_subjects}
#
# ── CRITICAL EVALUATION ─────────────────────────────
# 1. Missing subject handling:
#    The AI's code crashes with ZeroDivisionError when sem1 or sem2 is
#    empty ({}) because `len(sem1)` becomes 0.
#
# 2. .get() safety:
#    The AI iterates values() directly — fine here, but doesn't guard
#    against non-numeric grades (e.g. 'A+', None), which would crash.
#
# 3. Trend calculation:
#    Correct logic, but hardcoded equality check (==) on floats is risky.
#    Better to use abs(diff) < epsilon for "stable".
#
# 4. Edge cases missed:
#    - Empty dicts → ZeroDivisionError
#    - Single semester (one dict empty) → trend comparison meaningless
#    - Non-numeric grade values → TypeError
#    - No common subjects → common_subjects returns {} without comment
#
# 5. Pythonic quality:
#    Decent use of defaultdict; comprehension is clean.
#    Lacks type hints and docstrings.
# ──────────────────────────────────────────────────────────────────────
# ══════════════════════════════════════════════════════


def merge_semester_reports(
    sem1: dict[str, float],
    sem2: dict[str, float],
    stable_threshold: float = 0.1,
) -> dict:
    """Merge two semester grade dicts into a combined report.

    Produces combined GPA, grade trend, and list of common subjects.

    Args:
        sem1: Subject → numeric grade mapping for semester 1.
              Empty dict is allowed (treated as no data).
        sem2: Subject → numeric grade mapping for semester 2.
              Empty dict is allowed (treated as no data).
        stable_threshold: GPA difference below which trend is 'stable'.
                          Defaults to 0.1.

    Returns:
        Dict with keys:
            sem1_gpa        – float | None
            sem2_gpa        – float | None
            combined_gpa    – float | None (average across all unique subjects)
            trend           – 'improving' | 'declining' | 'stable' | 'insufficient_data'
            common_subjects – dict {subject: [sem1_grade, sem2_grade]}
            only_in_sem1    – list of subjects present only in semester 1
            only_in_sem2    – list of subjects present only in semester 2

    Example:
        >>> sem1 = {'math': 78, 'python': 82, 'english': 70}
        >>> sem2 = {'math': 85, 'python': 90, 'ml': 88}
        >>> report = merge_semester_reports(sem1, sem2)
        >>> report['trend']
        'improving'
    """
    # Helper: safe mean that returns None for empty dicts
    def _safe_mean(grades: dict[str, float]) -> Optional[float]:
        valid = [v for v in grades.values() if isinstance(v, (int, float))]
        return round(sum(valid) / len(valid), 2) if valid else None

    sem1_gpa = _safe_mean(sem1)
    sem2_gpa = _safe_mean(sem2)

    # Combined GPA across all unique subjects (average per subject first)
    all_subjects: defaultdict[str, list[float]] = defaultdict(list)
    for subj, grade in sem1.items():
        if isinstance(grade, (int, float)):
            all_subjects[subj].append(grade)
    for subj, grade in sem2.items():
        if isinstance(grade, (int, float)):
            all_subjects[subj].append(grade)

    subject_averages = [sum(g) / len(g) for g in all_subjects.values()]
    combined_gpa = round(sum(subject_averages) / len(subject_averages), 2) if subject_averages else None

    # Trend  (needs both semesters to have data)
    if sem1_gpa is None or sem2_gpa is None:
        trend = "insufficient_data"
    elif abs(sem2_gpa - sem1_gpa) < stable_threshold:
        trend = "stable"
    elif sem2_gpa > sem1_gpa:
        trend = "improving"
    else:
        trend = "declining"

    # Common subjects with both grades for detailed comparison
    common_subjects = {
        subj: [sem1[subj], sem2[subj]]
        for subj in sem1
        if subj in sem2
    }

    return {
        "sem1_gpa":        sem1_gpa,
        "sem2_gpa":        sem2_gpa,
        "combined_gpa":    combined_gpa,
        "trend":           trend,
        "common_subjects": common_subjects,
        "only_in_sem1":    [s for s in sem1 if s not in sem2],
        "only_in_sem2":    [s for s in sem2 if s not in sem1],
    }


# ──────────────────────────────────────────────────────────────────────
# PART C — Q1  (Written answer, no code required)
# ──────────────────────────────────────────────────────────────────────
# Dict Time Complexity:
#   Lookup  — Average O(1): Python computes hash(key) → direct index into
#             hash table. Worst case O(n) if many keys hash to the same
#             bucket (hash collision), forcing linear scan of the bucket.
#   Insert  — Average O(1): same hash computation + write to slot.
#             Amortised O(1) because resizing happens infrequently.
#   Delete  — Average O(1): find bucket via hash, remove entry.
#
#   Why O(1) average?  A good hash function distributes keys uniformly
#   across buckets.  With load factor kept below ~0.67 (CPython's limit),
#   the expected bucket length is O(1).
#
#   Hash functions:
#     int   → identity (hash(5) == 5) — perfect distribution for small ints
#     str   → SipHash-1-3 (randomised per interpreter start to prevent
#             hash-flooding DoS attacks)
#
#   Dict vs list:
#     Use dict when: membership test O(1), key-based access by non-integer
#                   label, frequency counting, caching/memoization.
#     Use list when: ordered sequence, index-based access, append-heavy
#                   workloads, or memory is tight (list < dict per item).


# PART C — Q3  (Written answer)
# Bug 1: freq[char] += 1 raises KeyError when char is seen for the first
#        time because the key doesn't exist yet.
#        Fix: freq[char] = freq.get(char, 0) + 1
#             (or use collections.Counter / defaultdict(int))
#
# Bug 2: sorted(freq, ...) iterates over dict *keys* only.
#        The function returns a list of strings, not (key, count) pairs,
#        so the count information is discarded.
#        Fix: sorted(freq.items(), key=lambda x: x[1], reverse=True)
#             and return the resulting list of tuples.


# ══════════════════════════════════════════════════════
# DEMO
# ══════════════════════════════════════════════════════

if __name__ == "__main__":
    print("=" * 50)
    print("  PART C — group_anagrams")
    print("=" * 50)
    words = ['eat', 'tea', 'tan', 'ate', 'nat', 'bat']
    result = group_anagrams(words)
    for key, grp in result.items():
        print(f"  [{key}] → {grp}")

    print("\n" + "=" * 50)
    print("  PART C — char_freq (bugs fixed)")
    print("=" * 50)
    print(char_freq("hello world"))

    print("\n" + "=" * 50)
    print("  PART D — merge_semester_reports (improved)")
    print("=" * 50)
    sem1 = {"math": 78, "python": 82, "english": 70}
    sem2 = {"math": 85, "python": 90, "ml": 88}
    report = merge_semester_reports(sem1, sem2)
    for k, v in report.items():
        print(f"  {k:20s}: {v}")

    # Edge case: empty semester
    edge = merge_semester_reports({}, sem2)
    print(f"\n  Empty sem1 trend: {edge['trend']}")   # insufficient_data
