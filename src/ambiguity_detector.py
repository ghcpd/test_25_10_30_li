import re
import json
import logging
from typing import Any, Dict, List, Tuple, Union

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Keywords mapping: keyword -> (ambiguity_type, template)
KEYWORD_MAP = {
    "simpler": ("subjective_adjective", "What does 'simpler' mean? Fewer elements, simpler navigation, or fewer colors?"),
    "simplify": ("subjective_adjective", "What does 'simpler' mean? Fewer elements, simpler navigation, or fewer colors?"),
    "modern": ("subjective_adjective", "What does 'modern' mean? Updated typography, layout, or color scheme?"),
    "faster": ("vague_verb_time", "What should 'faster' prioritize? Page load, API response, or perceived performance?"),
    "intuitive": ("subjective_adjective", "What does 'intuitive' mean? Clearer labels, fewer steps, or better onboarding?"),
    "optimize": ("vague_verb", "What do you want to optimize? Load time, CPU usage, or memory?"),
    "improve": ("vague_verb", "How should this be improved? Functionality, performance, or usability?"),
    "enhance": ("vague_verb", "How should this be enhanced? Functionality, performance, or visual clarity?"),
    "professional": ("subjective_adjective", "What defines 'professional' here? Color palette, language, or layout?"),
    "vibrant": ("subjective_adjective", "By 'vibrant' do you mean brighter colors, higher contrast, or more variety?"),
    "organized": ("subjective_adjective", "What does 'organized' mean? Grouping sections, consistent spacing, or navigation hierarchy?"),
    "smoother": ("vague_verb", "What should be smoother? Animations, transitions, or interactions?"),
    "clearer": ("subjective_adjective", "What should be clearer? Icons, labels, or error messages?"),
    "relevant": ("vague_verb", "How should results become more relevant? Ranking, filtering, or personalization?"),
    "easier": ("subjective_adjective", "What does 'easier' mean? Fewer steps, clearer labels, or better defaults?"),
}

SENTENCE_SPLIT_RE = re.compile(r"(?<=[.!?])\s+")
WORD_BOUNDARY = re.compile(r"\b{kw}\b")


def extract_strings(content: Any, path: str = "root") -> List[str]:
    """
    Recursively extract all strings from nested content (dicts/lists/strings). Skip non-strings and log a warning.
    """
    strings = []
    if isinstance(content, str):
        strings.append(content)
    elif isinstance(content, list):
        if not content:
            logger.warning("Empty list at %s, skipping", path)
        for i, item in enumerate(content):
            strings.extend(extract_strings(item, f"{path}[{i}]") )
    elif isinstance(content, dict):
        if not content:
            logger.warning("Empty dict at %s, skipping", path)
        for k, v in content.items():
            strings.extend(extract_strings(v, f"{path}.{k}"))
    elif content is None:
        logger.warning("Null value at %s, skipping", path)
    else:
        # numbers, booleans - skip
        logger.warning("Non-string input at %s: %s; skipping", path, type(content).__name__)
    return strings


def split_sentences(text: str) -> List[str]:
    """Split a block of text into sentences."""
    if not text.strip():
        return []
    sentences = re.split(SENTENCE_SPLIT_RE, text.strip())
    # normalize whitespace
    return [s.strip() for s in sentences if s.strip()]


def detect_ambiguity(sentence: str, keyword_map: Dict[str, Tuple[str, str]] = KEYWORD_MAP) -> List[Dict[str, str]]:
    """
    Detect ambiguous keywords in a sentence. Return a list of objects with keyword, ambiguity_type and clarification.
    """
    found = []
    low = sentence.lower()
    for kw, (atype, template) in keyword_map.items():
        # simple word boundary matching
        if re.search(rf"\b{re.escape(kw)}\b", low):
            found.append({
                "keyword": kw,
                "ambiguity_type": atype,
                "clarification_prompt": template,
            })
    return found


def analyze_discussions(discussions: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    reports = []
    for d in discussions:
        d_id = d.get("id")
        content = d.get("content")
        # Extract strings recursively
        strings = extract_strings(content, path=f"discussion[{d_id}]")
        sentences = []
        for s in strings:
            sentences.extend(split_sentences(s))
        findings = []
        for sentence in sentences:
            det = detect_ambiguity(sentence)
            if det:
                # Combine multiple keywords if they exist
                ambiguity_types = ", ".join(sorted({x['ambiguity_type'] for x in det}))
                # Combine prompts
                prompts = " ".join({x['clarification_prompt'] for x in det})
                findings.append({
                    "sentence": sentence,
                    "ambiguity_type": ambiguity_types,
                    "clarification_prompt": prompts,
                })
        reports.append({
            "discussion_id": d_id,
            "total_sentences": len(sentences),
            "ambiguous_sentences": len(findings),
            "findings": findings,
        })
    return reports


def save_report(reports: List[Dict[str, Any]], outpath: str) -> None:
    with open(outpath, "w", encoding="utf-8") as f:
        json.dump({"reports": reports}, f, indent=2, ensure_ascii=False)


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", help="JSON file with team discussions", required=True)
    parser.add_argument("--output", help="JSON report path", default="reports/ambiguity_report.json")
    args = parser.parse_args()

    with open(args.input, "r", encoding="utf-8") as f:
        data = json.load(f)
    discussions = data.get("team_discussions", [])
    reports = analyze_discussions(discussions)
    save_report(reports, args.output)
    logger.info("Saved report to %s", args.output)
