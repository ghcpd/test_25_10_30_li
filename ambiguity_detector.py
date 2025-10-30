import json
import re
import sys
from typing import Any, Dict, List


KEYWORD_MAP = {
    # keyword: (ambiguity_type, clarification_prompt)
    "simpler": ("subjective_adjective", "What does 'simpler' mean? Fewer elements, simpler navigation, or fewer colors?"),
    "simplify": ("subjective_adjective", "What does 'simplify' mean? Which elements should be removed or simplified?"),
    "modern": ("subjective_adjective", "What does 'modern' mean here? Minimalistic, flat, or material-style?"),
    "faster": ("vague_verb", "What specifically should be faster? Load times, interactions, or backend processing?"),
    "intuitive": ("subjective_adjective", "What does 'intuitive' mean? Better labels, clearer flows, or fewer steps?"),
    "optimize": ("vague_verb", "What part should be optimized? Rendering, queries, or network requests?"),
    "improve": ("vague_verb", "What specifically should be improved and what metric will show success?"),
    "enhance": ("vague_verb", "What does 'enhance' target? Visuals, performance, or accessibility?"),
    "professional": ("subjective_adjective", "What makes the app 'professional'? Typography, spacing, or tone of copy?"),
    "vibrant": ("subjective_adjective", "What does 'vibrant' mean? Brighter colors, higher contrast, or stronger accents?"),
    "organized": ("subjective_adjective", "How should it be organized? By task, frequency, or user role?"),
    "smoother": ("subjective_adjective", "What makes the flow 'smoother'? Fewer steps, animations, or clearer affordances?"),
    "clearer": ("subjective_adjective", "What should be clearer? Labels, error messages, or visual hierarchy?"),
    "relevant": ("subjective_adjective", "Relevant for whom? New users, power users, or admins?"),
    "easier": ("subjective_adjective", "What does 'easier' mean? Fewer clicks, better defaults, or clearer language?"),
}


SENTENCE_SPLIT_RE = re.compile(r"(?<=[\.\!?])\s+")


def extract_strings(obj: Any) -> List[str]:
    """Recursively extract strings from nested lists/dicts.

    Non-string primitives are skipped.
    """
    results: List[str] = []

    if obj is None:
        return results

    if isinstance(obj, str):
        # split into sentences and strip
        parts = [s.strip() for s in SENTENCE_SPLIT_RE.split(obj) if s.strip()]
        results.extend(parts)
        return results

    if isinstance(obj, list):
        for item in obj:
            results.extend(extract_strings(item))
        return results

    if isinstance(obj, dict):
        for v in obj.values():
            results.extend(extract_strings(v))
        return results

    # numbers, booleans etc. -> skip
    print(f"Warning: skipping non-string value of type {type(obj)}", file=sys.stderr)
    return results


def detect_ambiguity_in_sentence(sentence: str) -> Dict[str, Any]:
    found_keywords = []
    sentence_lower = sentence.lower()
    for kw in KEYWORD_MAP:
        # word boundary match to avoid substrings
        if re.search(r"\b" + re.escape(kw) + r"\b", sentence_lower):
            found_keywords.append(kw)

    if not found_keywords:
        return {}

    ambiguity_types = sorted({KEYWORD_MAP[k][0] for k in found_keywords})
    prompts = [KEYWORD_MAP[k][1] for k in found_keywords]
    clarification = " ".join(prompts)

    return {
        "sentence": sentence,
        "ambiguity_type": ",".join(ambiguity_types),
        "clarification_prompt": clarification,
        "keywords": found_keywords,
    }


def analyze_discussions(discussions: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    reports = []

    for d in discussions:
        discussion_id = d.get("id")
        content = d.get("content")
        sentences = extract_strings(content)

        findings = []
        for s in sentences:
            res = detect_ambiguity_in_sentence(s)
            if res:
                # remove internal keywords from output; not needed in final schema
                res.pop("keywords", None)
                findings.append(res)

        report = {
            "discussion_id": discussion_id,
            "total_sentences": len(sentences),
            "ambiguous_sentences": len(findings),
            "findings": findings,
        }
        reports.append(report)

    return reports


def main(input_json: str, output_json: str = None) -> int:
    with open(input_json, "r", encoding="utf-8") as f:
        data = json.load(f)

    discussions = data.get("team_discussions") or data.get("discussions") or []
    reports = analyze_discussions(discussions)

    out = {"reports": reports}

    if output_json:
        with open(output_json, "w", encoding="utf-8") as f:
            json.dump(out, f, indent=2, ensure_ascii=False)
        print(f"Wrote report to {output_json}")
    else:
        print(json.dumps(out, indent=2, ensure_ascii=False))

    return 0


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python ambiguity_detector.py <input_json> [<output_json>]")
        sys.exit(2)
    inp = sys.argv[1]
    outp = sys.argv[2] if len(sys.argv) > 2 else None
    sys.exit(main(inp, outp))
