"""
ambiguity_detector.py

Detects ambiguous/multi-interpretation statements in team design discussions.

Public API:
- analyze_discussions(data: dict|list) -> (reports: list, warnings: list)
- analyze_file(input_path: str, output_path: str) -> (reports: list, warnings: list)

CLI:
- Run as a script to process an input JSON and write an output JSON report.

Behavior:
- Recursively extracts strings from nested lists/dicts
- Splits strings into sentences
- Uses a keyword-based approach (with synonyms/variants) to flag ambiguous sentences
- Generates clarification prompts using predefined templates
- Skips non-string inputs (logs warnings)
"""

from __future__ import annotations

import json
import logging
import re
from typing import Any, Dict, List, Tuple

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger(__name__)

# Keyword definitions: each entry maps a set of synonyms to an ambiguity type and a clarification template.
KEYWORD_DEFINITIONS = [
    {
        "keywords": ["simpler", "simplify", "easy", "easier"],
        "ambiguity_type": "subjective_adjective",
        "template": "What does '{term}' mean? Fewer elements, simpler navigation, or fewer colors?"
    },
    {
        "keywords": ["modern"],
        "ambiguity_type": "subjective_adjective",
        "template": "What does '{term}' mean? A minimalist layout, updated colors, or new typography?"
    },
    {
        "keywords": ["faster", "fast"],
        "ambiguity_type": "subjective_adjective",
        "template": "What does '{term}' mean? Faster backend responses, smaller assets, or quicker UI transitions?"
    },
    {
        "keywords": ["intuitive", "intuition"],
        "ambiguity_type": "subjective_adjective",
        "template": "What does '{term}' mean? Clear labels, simpler navigation, or better onboarding?"
    },
    {
        "keywords": ["optimize", "optimise"],
        "ambiguity_type": "vague_verb",
        "template": "What do you want to '{term}'? Database queries, asset loading, or rendering optimizations?"
    },
    {
        "keywords": ["improve", "enhance"],
        "ambiguity_type": "vague_verb",
        "template": "What specifically should be '{term}'? Performance, readability, or visual design?"
    },
    {
        "keywords": ["professional"],
        "ambiguity_type": "subjective_adjective",
        "template": "What kind of 'professional' look is expected? Formal, minimalist, or corporate?"
    },
    {
        "keywords": ["vibrant"],
        "ambiguity_type": "subjective_adjective",
        "template": "What does '{term}' mean in practice—brighter colors, higher contrast, or accent colors?"
    },
    {
        "keywords": ["organized", "organize"],
        "ambiguity_type": "subjective_adjective",
        "template": "What does 'organized' mean? Grouping settings, consistent spacing, or clearer labels?"
    },
    {
        "keywords": ["smoother", "smooth"],
        "ambiguity_type": "subjective_adjective",
        "template": "What does '{term}' mean—smoother animations, transitions, or flow?"
    },
    {
        "keywords": ["clearer", "clear"],
        "ambiguity_type": "subjective_adjective",
        "template": "What does '{term}' mean—clearer language, clearer icons, or clearer layout?"
    },
    {
        "keywords": ["relevant"],
        "ambiguity_type": "subjective_adjective",
        "template": "What does 'relevant' mean—better ranking, filtering, or personalization?"
    }
]

# Precompile regex patterns for performance
COMPILED_PATTERNS: List[Tuple[re.Pattern, str, str]] = []  # (pattern, ambiguity_type, template)
for entry in KEYWORD_DEFINITIONS:
    for kw in entry["keywords"]:
        # match whole words; allow case-insensitive
        pattern = re.compile(r"\b" + re.escape(kw) + r"\b", re.IGNORECASE)
        COMPILED_PATTERNS.append((pattern, entry["ambiguity_type"], entry["template"]))

SENTENCE_SPLIT_RE = re.compile(r"(?<=[.!?])\s+")


def split_into_sentences(text: str) -> List[str]:
    if not isinstance(text, str):
        return []
    text = text.strip()
    if not text:
        return []
    parts = SENTENCE_SPLIT_RE.split(text)
    # If there was no terminal punctuation the whole text remains; keep it as one sentence
    sentences = [p.strip() for p in parts if p and p.strip()]
    return sentences


def extract_strings(obj: Any, discussion_id: Any, warnings: List[str]) -> List[str]:
    """Recursively extract all string values from nested structures.

    - Strings are returned as-is.
    - Lists and dicts are traversed recursively.
    - Non-strings are skipped and a warning is appended.
    - Empty lists/dicts produce a warning but no strings.
    """
    results: List[str] = []
    if obj is None:
        warnings.append(f"Skipping null content in discussion {discussion_id}.")
        return results
    if isinstance(obj, str):
        results.append(obj)
        return results
    if isinstance(obj, (list, tuple)):
        if len(obj) == 0:
            warnings.append(f"Skipping empty list in discussion {discussion_id}.")
            return results
        for item in obj:
            if isinstance(item, (str, list, dict)):
                results.extend(extract_strings(item, discussion_id, warnings))
            else:
                warnings.append(f"Skipping non-string content in discussion {discussion_id}: {item!r} ({type(item).__name__}).")
        return results
    if isinstance(obj, dict):
        if len(obj) == 0:
            warnings.append(f"Skipping empty dict in discussion {discussion_id}.")
            return results
        for v in obj.values():
            results.extend(extract_strings(v, discussion_id, warnings))
        return results

    # Non-string scalar (int/float/bool/etc.)
    warnings.append(f"Skipping non-string content in discussion {discussion_id}: {obj!r} ({type(obj).__name__}).")
    return results


def detect_ambiguity_in_sentence(sentence: str) -> Tuple[str, str] | None:
    """Detect ambiguous keywords in a sentence.

    Returns (ambiguity_type, clarification_prompt) if any keyword matches, otherwise None.
    If multiple keywords are found the types are combined and prompts concatenated.
    """
    found_types = set()
    prompts = []
    matched_terms_lower = set()

    for pattern, ambiguity_type, template in COMPILED_PATTERNS:
        m = pattern.search(sentence)
        if m:
            term = m.group(0)
            # Avoid duplicate prompts for same matched term (case-insensitive)
            lower = term.lower()
            if lower in matched_terms_lower:
                continue
            matched_terms_lower.add(lower)
            found_types.add(ambiguity_type)
            prompts.append(template.format(term=term))

    if not prompts:
        return None
    combined_type = ", ".join(sorted(found_types))
    combined_prompt = " ".join(prompts)
    return combined_type, combined_prompt


def analyze_discussions(data: Any) -> Tuple[List[Dict[str, Any]], List[str]]:
    """Analyze parsed JSON data (either a dict with `team_discussions` or a list of discussions).

    Returns:
      - reports: list of per-discussion report dicts
      - warnings: list of warning strings
    """
    warnings: List[str] = []

    if isinstance(data, dict) and "team_discussions" in data:
        discussions = data["team_discussions"]
    elif isinstance(data, list):
        discussions = data
    else:
        raise ValueError("Input must be a dict with 'team_discussions' or a list of discussions")

    reports: List[Dict[str, Any]] = []

    for disc in discussions:
        discussion_id = disc.get("id")
        content = disc.get("content")
        per_disc_warnings: List[str] = []

        # Extract strings and split into sentences
        extracted_sentences: List[str] = []
        strings = extract_strings(content, discussion_id, per_disc_warnings)
        for s in strings:
            extracted_sentences.extend(split_into_sentences(s))

        findings: List[Dict[str, Any]] = []
        for sentence in extracted_sentences:
            detected = detect_ambiguity_in_sentence(sentence)
            if detected:
                ambiguity_type, prompt = detected
                findings.append({
                    "sentence": sentence,
                    "ambiguity_type": ambiguity_type,
                    "clarification_prompt": prompt
                })

        report = {
            "discussion_id": discussion_id,
            "total_sentences": len(extracted_sentences),
            "ambiguous_sentences": len(findings),
            "findings": findings,
        }
        reports.append(report)

        # aggregate warnings
        if per_disc_warnings:
            warnings.extend(per_disc_warnings)

    return reports, warnings


def analyze_file(input_path: str, output_path: str) -> Tuple[List[Dict[str, Any]], List[str]]:
    with open(input_path, "r", encoding="utf-8") as fh:
        data = json.load(fh)

    reports, warnings = analyze_discussions(data)

    out = {
        "reports": reports,
        "warnings": warnings,
    }
    with open(output_path, "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=2, ensure_ascii=False)

    logger.info("Wrote report to %s", output_path)
    if warnings:
        for w in warnings:
            logger.warning(w)

    return reports, warnings


if __name__ == "__main__":
    import argparse
    import os

    parser = argparse.ArgumentParser(description="Detect ambiguous design statements in team discussions JSON")
    parser.add_argument("input", help="Path to input JSON file (e.g., team_discussions.json)")
    parser.add_argument("output", nargs="?", help="Output JSON path (default: ambiguity_reports.json)")
    args = parser.parse_args()

    input_path = args.input
    output_path = args.output or os.path.splitext(input_path)[0] + "_ambiguity_reports.json"

    analyze_file(input_path, output_path)
