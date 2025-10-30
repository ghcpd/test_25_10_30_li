"""
Ambiguity Detection Module for Team Design Discussions

This module provides functionality to detect ambiguous and multi-interpretation
statements in team design discussions using keyword-based analysis.
"""

import re
from typing import Any, Dict, List, Tuple, Optional
import logging

# Configure logging
logging.basicConfig(level=logging.WARNING, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)


class AmbiguityDetector:
    """Detects ambiguous statements in design discussions."""

    # Ambiguity keywords with their categorization and clarification templates
    AMBIGUITY_KEYWORDS = {
        "simpler": {
            "category": "subjective_adjective",
            "clarification": "What does 'simpler' mean? Fewer elements, simpler navigation, or fewer colors?"
        },
        "modern": {
            "category": "subjective_adjective",
            "clarification": "What does 'modern' mean? Updated design patterns, current technology stack, or visual aesthetics?"
        },
        "faster": {
            "category": "vague_verb",
            "clarification": "What does 'faster' mean? Reduced load time, quicker navigation, or faster processing?"
        },
        "intuitive": {
            "category": "subjective_adjective",
            "clarification": "What does 'intuitive' mean? Self-explanatory UI, minimal learning curve, or familiar patterns?"
        },
        "optimize": {
            "category": "vague_verb",
            "clarification": "What does 'optimize' mean? Improve performance, reduce resource usage, or enhance user experience?"
        },
        "improve": {
            "category": "vague_verb",
            "clarification": "What does 'improve' mean? Enhance functionality, fix issues, or increase user satisfaction?"
        },
        "professional": {
            "category": "subjective_adjective",
            "clarification": "What does 'professional' mean? Polished design, formal tone, or enterprise-level quality?"
        },
        "vibrant": {
            "category": "subjective_adjective",
            "clarification": "What does 'vibrant' mean? Bright colors, saturated hues, or energetic atmosphere?"
        },
        "organized": {
            "category": "subjective_adjective",
            "clarification": "What does 'organized' mean? Logical structure, clear hierarchy, or minimal visual clutter?"
        },
        "smoother": {
            "category": "subjective_adjective",
            "clarification": "What does 'smoother' mean? More fluid animations, easier workflow, or better transitions?"
        },
        "clearer": {
            "category": "subjective_adjective",
            "clarification": "What does 'clearer' mean? More readable text, simpler design, or better visual hierarchy?"
        },
        "relevant": {
            "category": "subjective_adjective",
            "clarification": "What does 'relevant' mean? Contextually appropriate, user-specific, or timely content?"
        }
    }

    def __init__(self):
        """Initialize the ambiguity detector."""
        self.processed_items = 0
        self.skipped_items = 0

    def _extract_sentences(self, text: str) -> List[str]:
        """
        Extract sentences from text using period, question mark, and exclamation mark.

        Args:
            text: Input text to extract sentences from

        Returns:
            List of sentences
        """
        # Split by sentence delimiters while preserving the delimiter
        sentences = re.split(r'(?<=[.!?])\s+', text.strip())
        return [s.strip() for s in sentences if s.strip()]

    def _detect_ambiguous_keywords(self, sentence: str) -> List[Dict[str, str]]:
        """
        Detect ambiguous keywords in a sentence.

        Args:
            sentence: The sentence to analyze

        Returns:
            List of dictionaries containing detected keywords with their metadata
        """
        detected = []
        sentence_lower = sentence.lower()

        for keyword, metadata in self.AMBIGUITY_KEYWORDS.items():
            # Use word boundary regex to match whole words only
            if re.search(r'\b' + keyword + r'\b', sentence_lower):
                detected.append({
                    "keyword": keyword,
                    "category": metadata["category"],
                    "clarification": metadata["clarification"]
                })

        return detected

    def _recursively_extract_strings(self, obj: Any, strings: Optional[List[str]] = None) -> List[str]:
        """
        Recursively extract all strings from nested data structures.

        Args:
            obj: The object to extract strings from (can be str, list, dict, or other)
            strings: Accumulator list for extracted strings

        Returns:
            List of extracted strings
        """
        if strings is None:
            strings = []

        if isinstance(obj, str):
            if obj.strip():  # Only add non-empty strings
                strings.append(obj)
            self.processed_items += 1

        elif isinstance(obj, list):
            if not obj:  # Skip empty lists
                self.skipped_items += 1
                return strings
            for item in obj:
                self._recursively_extract_strings(item, strings)

        elif isinstance(obj, dict):
            if not obj:  # Skip empty dictionaries
                self.skipped_items += 1
                return strings
            for value in obj.values():
                self._recursively_extract_strings(value, strings)

        else:
            # Non-string, non-container types (numbers, booleans, None, etc.)
            if obj is not None:
                logger.warning(f"Skipped non-string input: {type(obj).__name__} = {obj}")
            self.skipped_items += 1

        return strings

    def analyze_discussion(self, discussion: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analyze a single discussion for ambiguous statements.

        Args:
            discussion: Dictionary containing 'id' and 'content' keys

        Returns:
            Dictionary with analysis results
        """
        discussion_id = discussion.get("id")
        content = discussion.get("content")

        # Extract all strings from content
        self.processed_items = 0
        self.skipped_items = 0
        extracted_strings = self._recursively_extract_strings(content)

        # Extract all sentences from the content
        all_sentences = []
        for extracted_str in extracted_strings:
            all_sentences.extend(self._extract_sentences(extracted_str))

        # Analyze each sentence for ambiguity
        findings = []
        for sentence in all_sentences:
            detected_keywords = self._detect_ambiguous_keywords(sentence)
            if detected_keywords:
                for keyword_data in detected_keywords:
                    findings.append({
                        "sentence": sentence,
                        "ambiguity_type": keyword_data["category"],
                        "clarification_prompt": keyword_data["clarification"]
                    })

        # Build report
        report = {
            "discussion_id": discussion_id,
            "total_sentences": len(all_sentences),
            "ambiguous_sentences": len(findings),
            "findings": findings
        }

        return report

    def analyze_discussions(self, discussions: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Analyze multiple discussions.

        Args:
            discussions: List of discussion dictionaries

        Returns:
            List of analysis reports
        """
        reports = []
        for discussion in discussions:
            report = self.analyze_discussion(discussion)
            reports.append(report)
        return reports

    def get_statistics(self, reports: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Calculate statistics from analysis reports.

        Args:
            reports: List of analysis reports

        Returns:
            Dictionary containing aggregated statistics
        """
        total_discussions = len(reports)
        total_sentences = sum(r["total_sentences"] for r in reports)
        total_ambiguous = sum(r["ambiguous_sentences"] for r in reports)

        ambiguous_discussions = sum(1 for r in reports if r["ambiguous_sentences"] > 0)

        # Count by ambiguity type
        type_counts = {}
        for report in reports:
            for finding in report["findings"]:
                ambig_type = finding["ambiguity_type"]
                type_counts[ambig_type] = type_counts.get(ambig_type, 0) + 1

        return {
            "total_discussions": total_discussions,
            "total_sentences": total_sentences,
            "total_ambiguous_sentences": total_ambiguous,
            "discussions_with_ambiguity": ambiguous_discussions,
            "ambiguity_types": type_counts,
            "coverage": f"{(ambiguous_discussions / total_discussions * 100):.1f}%" if total_discussions > 0 else "0%",
            "ambiguity_rate": f"{(total_ambiguous / total_sentences * 100):.1f}%" if total_sentences > 0 else "0%"
        }
