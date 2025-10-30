import json
import re
from typing import Any, Dict, List, Tuple
import logging

logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)
handler = logging.StreamHandler()
handler.setFormatter(logging.Formatter('%(levelname)s:%(message)s'))
logger.addHandler(handler)


# Define keywords and templates for ambiguity
KEYWORD_TEMPLATES = {
    "simpler": ("subjective_adjective", "What does 'simpler' mean? Fewer elements, simpler navigation, or fewer colors?"),
    "simplify": ("subjective_adjective", "What does 'simplify' mean? Fewer elements, simpler navigation, or fewer colors?"),
    "modern": ("subjective_adjective", "What does 'modern' mean? Minimal, material-based, or high-contrast?"),
    "faster": ("vague_verb", "What does 'faster' mean? Faster load times, faster transitions, or faster backend processing?"),
    "intuitive": ("subjective_adjective", "What does 'intuitive' mean? Better labeling, fewer steps, or clearer icons?"),
    "optimize": ("vague_verb", "What does 'optimize' mean? Optimize for speed, memory, or developer experience?"),
    "improve": ("vague_verb", "What does 'improve' mean? Improve performance, UX, or error handling?"),
    "professional": ("subjective_adjective", "What does 'professional' mean? More formal, cleaner layout, or stricter color palette?"),
    "vibrant": ("subjective_adjective", "What does 'vibrant' mean? Brighter colors, higher saturation, or more varied palette?"),
    "organized": ("subjective_adjective", "What does 'organized' mean? Fewer sections, grouped settings, or better labeling?"),
    "smoother": ("subjective_adjective", "What does 'smoother' mean? Fewer jarring transitions, faster animations, or fewer steps?"),
    "clearer": ("subjective_adjective", "What does 'clearer' mean? Clearer labels, clearer icons, or simplified layout?"),
    "relevant": ("vague_verb", "What does 'relevant' mean? Based on recency, user preferences, or behavior?"),
    "enhance": ("vague_verb", "What does 'enhance' mean? Enhance readability, performance, or feature set?"),
    "reduce": ("vague_verb", "What does 'reduce' mean? Reduce content, reduce options, or reduce visual noise?"),
    "easier": ("subjective_adjective", "What does 'easier' mean? Fewer steps, clearer labeling, or better defaults?"),
}

# Precompile regex for sentence splitting
SENTENCE_SPLIT_RE = re.compile(r"(?<=[.!?])\s+")

WORD_REPLACER = re.compile(r"[^\w']+")


def extract_strings(obj: Any) -> List[str]:
    """Recursively extract all strings from nested structures."""
    strings: List[str] = []

    if isinstance(obj, str):
        strings.append(obj.strip())
    elif isinstance(obj, dict):
        if not obj:
            logger.warning("Empty dictionary encountered; skipping.")
        for v in obj.values():
            strings.extend(extract_strings(v))
    elif isinstance(obj, list):
        if not obj:
            logger.warning("Empty list encountered; skipping.")
        for item in obj:
            strings.extend(extract_strings(item))
    elif obj is None:
        logger.warning("Null value encountered; skipping.")
    else:
        logger.warning(f"Non-string/non-collection value encountered: {obj} (type: {type(obj)}) - skipping")

    return strings


def split_sentences(text: str) -> List[str]:
    # Split sentences using punctuation, filter short sentences
    parts = [p.strip() for p in SENTENCE_SPLIT_RE.split(text) if p.strip()]
    # If no punctuation split found, return the text as one sentence if not empty
    if not parts and text.strip():
        return [text.strip()]
    return parts


def find_keywords_in_sentence(sentence: str) -> List[Tuple[str, str]]:
    """Return list of tuples (keyword, ambiguity_type) found in a sentence."""
    found = []
    lowered = sentence.lower()
    for kw, (atype, template) in KEYWORD_TEMPLATES.items():
        # match whole word
        if re.search(rf"\b{re.escape(kw)}\b", lowered):
            found.append((kw, atype))
    return found


def generate_clarification_prompt(keywords: List[str]) -> str:
    parts = []
    for kw in keywords:
        template = KEYWORD_TEMPLATES.get(kw, ("vague", f"What does '{kw}' mean?"))[1]
        parts.append(template)
    return " Also, ".join(parts)


def analyze_discussions(data: Dict[str, Any]) -> Dict[str, Any]:
    """Analyze discussions and return a report structure."""
    results = {"reports": [], "warnings": []}
    discussions = data.get("team_discussions", [])

    for disc in discussions:
        disc_id = disc.get("id")
        content = disc.get("content")
        strings = extract_strings(content)
        total_sentences = 0
        ambiguous_sentences_count = 0
        findings: List[Dict[str, Any]] = []

        for st in strings:
            # handle empty strings
            if not st or not st.strip():
                continue
            sents = split_sentences(st)

            for sent in sents:
                if not sent.strip():
                    continue
                total_sentences += 1
                found_keywords = find_keywords_in_sentence(sent)
                if found_keywords:
                    ambiguous_sentences_count += 1
                    kws = [k for k, _ in found_keywords]
                    types = list({t for _, t in found_keywords})
                    prompt = generate_clarification_prompt(kws)
                    findings.append({
                        "sentence": sent,
                        "keywords": kws,
                        "ambiguity_type": ",".join(types),
                        "clarification_prompt": prompt,
                    })

        report = {
            "discussion_id": disc_id,
            "total_sentences": total_sentences,
            "ambiguous_sentences": ambiguous_sentences_count,
            "findings": findings,
        }
        results["reports"].append(report)

    return results


def load_json_file(path: str) -> Dict[str, Any]:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def save_json_file(obj: Dict[str, Any], path: str) -> None:
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Ambiguity Detector for team discussions")
    parser.add_argument("input", type=str, help="Path to team_discussions.json")
    parser.add_argument("output", type=str, help="Path for output report JSON")
    args = parser.parse_args()

    data = load_json_file(args.input)
    report = analyze_discussions(data)
    save_json_file(report, args.output)
    print(f"Report written to {args.output}")
