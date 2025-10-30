"""
Comprehensive Test Suite for Ambiguity Detection

Tests cover:
- Basic keyword detection
- Nested content extraction
- Edge cases (empty containers, non-string types, etc.)
- Sentence extraction
- Report generation
- Statistics calculation
"""

import unittest
import json
import sys
from pathlib import Path
from ambiguity_detector import AmbiguityDetector


class TestAmbiguityDetector(unittest.TestCase):
    """Test cases for the AmbiguityDetector class."""

    def setUp(self):
        """Initialize detector for each test."""
        self.detector = AmbiguityDetector()

    def test_simple_string_with_ambiguous_keyword(self):
        """Test detection of ambiguous keywords in simple strings."""
        discussion = {
            "id": 1,
            "content": "The UI should be simpler for users."
        }
        report = self.detector.analyze_discussion(discussion)
        
        self.assertEqual(report["discussion_id"], 1)
        self.assertEqual(report["total_sentences"], 1)
        self.assertGreater(report["ambiguous_sentences"], 0)
        self.assertIn("simpler", report["findings"][0]["clarification_prompt"].lower())

    def test_multiple_ambiguous_keywords(self):
        """Test detection of multiple keywords in a single sentence."""
        discussion = {
            "id": 2,
            "content": "Make the app faster and simpler."
        }
        report = self.detector.analyze_discussion(discussion)
        
        # Should detect both 'faster' and 'simpler'
        self.assertGreaterEqual(report["ambiguous_sentences"], 1)

    def test_nested_list_content(self):
        """Test recursive extraction from nested lists."""
        discussion = {
            "id": 3,
            "content": ["The UI should be simpler.", "Make it faster."]
        }
        report = self.detector.analyze_discussion(discussion)
        
        self.assertEqual(report["total_sentences"], 2)
        self.assertGreater(report["ambiguous_sentences"], 0)

    def test_nested_dict_content(self):
        """Test recursive extraction from nested dictionaries."""
        discussion = {
            "id": 4,
            "content": {
                "page1": "The layout should be simpler.",
                "page2": "Add a modern look."
            }
        }
        report = self.detector.analyze_discussion(discussion)
        
        self.assertGreater(report["total_sentences"], 0)
        self.assertGreater(report["ambiguous_sentences"], 0)

    def test_deeply_nested_structure(self):
        """Test extraction from deeply nested structures."""
        discussion = {
            "id": 5,
            "content": {
                "section1": {
                    "subsection": ["Make colors more vibrant.", "Improve readability."]
                },
                "section2": ["Icons should be more intuitive."]
            }
        }
        report = self.detector.analyze_discussion(discussion)
        
        self.assertGreater(report["total_sentences"], 0)
        self.assertGreater(report["ambiguous_sentences"], 0)

    def test_empty_string(self):
        """Test handling of empty strings."""
        discussion = {
            "id": 6,
            "content": ""
        }
        report = self.detector.analyze_discussion(discussion)
        
        self.assertEqual(report["total_sentences"], 0)
        self.assertEqual(report["ambiguous_sentences"], 0)

    def test_empty_list(self):
        """Test handling of empty lists."""
        discussion = {
            "id": 7,
            "content": []
        }
        report = self.detector.analyze_discussion(discussion)
        
        self.assertEqual(report["total_sentences"], 0)
        self.assertEqual(report["ambiguous_sentences"], 0)

    def test_empty_dict(self):
        """Test handling of empty dictionaries."""
        discussion = {
            "id": 8,
            "content": {}
        }
        report = self.detector.analyze_discussion(discussion)
        
        self.assertEqual(report["total_sentences"], 0)
        self.assertEqual(report["ambiguous_sentences"], 0)

    def test_mixed_content_with_numbers(self):
        """Test handling of mixed content including numbers."""
        discussion = {
            "id": 9,
            "content": [
                "The UI should be simpler.",
                123,
                "Make it faster."
            ]
        }
        report = self.detector.analyze_discussion(discussion)
        
        # Should handle numbers gracefully
        self.assertGreater(report["total_sentences"], 0)
        self.assertGreater(report["ambiguous_sentences"], 0)

    def test_mixed_content_with_none(self):
        """Test handling of None values."""
        discussion = {
            "id": 10,
            "content": ["The UI should be simpler.", None, "Make it faster."]
        }
        report = self.detector.analyze_discussion(discussion)
        
        self.assertGreater(report["total_sentences"], 0)

    def test_mixed_content_with_boolean(self):
        """Test handling of boolean values."""
        discussion = {
            "id": 11,
            "content": ["The UI should be simpler.", True, False, "Make it faster."]
        }
        report = self.detector.analyze_discussion(discussion)
        
        self.assertGreater(report["total_sentences"], 0)

    def test_whitespace_only_string(self):
        """Test handling of whitespace-only strings."""
        discussion = {
            "id": 12,
            "content": "   \n\t  "
        }
        report = self.detector.analyze_discussion(discussion)
        
        self.assertEqual(report["total_sentences"], 0)

    def test_case_insensitive_keyword_detection(self):
        """Test that keyword detection is case-insensitive."""
        discussion = {
            "id": 13,
            "content": "The UI should be SIMPLER for users."
        }
        report = self.detector.analyze_discussion(discussion)
        
        self.assertGreater(report["ambiguous_sentences"], 0)

    def test_keyword_in_different_positions(self):
        """Test keyword detection at different positions in sentence."""
        # Beginning
        disc1 = {"id": 14, "content": "Simpler UI is needed."}
        report1 = self.detector.analyze_discussion(disc1)
        self.assertGreater(report1["ambiguous_sentences"], 0)
        
        # Middle
        disc2 = {"id": 15, "content": "The UI should be simpler now."}
        report2 = self.detector.analyze_discussion(disc2)
        self.assertGreater(report2["ambiguous_sentences"], 0)
        
        # End
        disc3 = {"id": 16, "content": "Make it simpler."}
        report3 = self.detector.analyze_discussion(disc3)
        self.assertGreater(report3["ambiguous_sentences"], 0)

    def test_keyword_as_substring_not_matched(self):
        """Test that keywords are not matched as substrings."""
        discussion = {
            "id": 17,
            "content": "The simplify function works well."
        }
        report = self.detector.analyze_discussion(discussion)
        
        # Should not detect "simpler" in "simplify"
        ambiguous_found = any("simpler" in f.get("clarification_prompt", "").lower() 
                             for f in report["findings"])
        self.assertFalse(ambiguous_found)

    def test_multiple_sentences(self):
        """Test sentence extraction and ambiguity detection across multiple sentences."""
        discussion = {
            "id": 18,
            "content": "The UI should be simpler. Add a modern look. Improve the performance."
        }
        report = self.detector.analyze_discussion(discussion)
        
        self.assertEqual(report["total_sentences"], 3)
        self.assertGreater(report["ambiguous_sentences"], 0)

    def test_sentences_with_different_delimiters(self):
        """Test sentence extraction with question marks and exclamation marks."""
        discussion = {
            "id": 19,
            "content": "Is the UI simpler? Yes! Make it faster."
        }
        report = self.detector.analyze_discussion(discussion)
        
        self.assertGreater(report["total_sentences"], 0)

    def test_no_ambiguous_keywords(self):
        """Test sentences without ambiguous keywords."""
        discussion = {
            "id": 20,
            "content": "Add a red button. Update the logo. Change the font to Arial."
        }
        report = self.detector.analyze_discussion(discussion)
        
        self.assertEqual(report["ambiguous_sentences"], 0)

    def test_all_ambiguous_keywords(self):
        """Test detection of all supported ambiguous keywords."""
        keywords = [
            "simpler", "modern", "faster", "intuitive", "optimize",
            "improve", "professional", "vibrant", "organized", 
            "smoother", "clearer", "relevant"
        ]
        
        for i, keyword in enumerate(keywords):
            discussion = {
                "id": 100 + i,
                "content": f"The UI should be {keyword}."
            }
            report = self.detector.analyze_discussion(discussion)
            self.assertGreater(report["ambiguous_sentences"], 0,
                             f"Failed to detect keyword: {keyword}")

    def test_batch_analysis(self):
        """Test analyzing multiple discussions at once."""
        discussions = [
            {"id": 1, "content": "The UI should be simpler."},
            {"id": 2, "content": "Add a modern look."},
            {"id": 3, "content": "Red button is sufficient."}
        ]
        reports = self.detector.analyze_discussions(discussions)
        
        self.assertEqual(len(reports), 3)
        self.assertGreater(reports[0]["ambiguous_sentences"], 0)
        self.assertGreater(reports[1]["ambiguous_sentences"], 0)
        self.assertEqual(reports[2]["ambiguous_sentences"], 0)

    def test_statistics_calculation(self):
        """Test statistics aggregation."""
        discussions = [
            {"id": 1, "content": "The UI should be simpler and faster."},
            {"id": 2, "content": "Red button."},
            {"id": 3, "content": "Improve and optimize the code."}
        ]
        reports = self.detector.analyze_discussions(discussions)
        stats = self.detector.get_statistics(reports)
        
        self.assertEqual(stats["total_discussions"], 3)
        self.assertGreater(stats["total_ambiguous_sentences"], 0)
        self.assertIn("ambiguity_types", stats)
        self.assertIn("coverage", stats)
        self.assertIn("ambiguity_rate", stats)

    def test_clarification_prompts_are_meaningful(self):
        """Test that clarification prompts are provided for each finding."""
        discussion = {
            "id": 121,
            "content": "Make the UI simpler and faster."
        }
        report = self.detector.analyze_discussion(discussion)
        
        for finding in report["findings"]:
            self.assertIn("clarification_prompt", finding)
            self.assertGreater(len(finding["clarification_prompt"]), 10)
            self.assertIn("?", finding["clarification_prompt"])

    def test_finding_structure(self):
        """Test that findings have the correct structure."""
        discussion = {
            "id": 122,
            "content": "Make the UI simpler."
        }
        report = self.detector.analyze_discussion(discussion)
        
        self.assertGreater(len(report["findings"]), 0)
        finding = report["findings"][0]
        
        self.assertIn("sentence", finding)
        self.assertIn("ambiguity_type", finding)
        self.assertIn("clarification_prompt", finding)
        self.assertIsInstance(finding["sentence"], str)
        self.assertIsInstance(finding["ambiguity_type"], str)
        self.assertIsInstance(finding["clarification_prompt"], str)


class TestRegressionCases(unittest.TestCase):
    """Regression tests for specific scenarios."""

    def setUp(self):
        """Initialize detector for each test."""
        self.detector = AmbiguityDetector()

    def test_real_world_discussion(self):
        """Test with real-world discussion structure from team_discussions.json."""
        discussion = {
            "id": 4,
            "content": {
                "page1": ["Simplify layout.", "Make colors more vibrant."],
                "page2": ["Icons should be more intuitive."]
            }
        }
        report = self.detector.analyze_discussion(discussion)
        
        self.assertEqual(report["discussion_id"], 4)
        self.assertGreater(report["total_sentences"], 0)
        self.assertGreater(report["ambiguous_sentences"], 0)

    def test_complex_nested_list_dict_mix(self):
        """Test with complex mixed nesting."""
        discussion = {
            "id": 200,
            "content": [
                "Start here.",
                {
                    "level1": [
                        "Make it simpler.",
                        {"level2": "Add a modern look."}
                    ]
                },
                "End here."
            ]
        }
        report = self.detector.analyze_discussion(discussion)
        
        self.assertGreater(report["total_sentences"], 0)
        self.assertGreater(report["ambiguous_sentences"], 0)

    def test_discussion_with_contradictory_keywords(self):
        """Test sentence with multiple conflicting ambiguous terms."""
        discussion = {
            "id": 201,
            "content": "Optimize and simplify while improving and organizing the interface."
        }
        report = self.detector.analyze_discussion(discussion)
        
        # Multiple keywords in single sentence
        self.assertGreater(report["ambiguous_sentences"], 0)


class TestEdgeCases(unittest.TestCase):
    """Test edge cases and error handling."""

    def setUp(self):
        """Initialize detector for each test."""
        self.detector = AmbiguityDetector()

    def test_very_long_sentence(self):
        """Test handling of very long sentences."""
        long_sentence = "The UI should be simpler and " + "more " * 100 + "simpler."
        discussion = {"id": 300, "content": long_sentence}
        report = self.detector.analyze_discussion(discussion)
        
        self.assertGreater(report["ambiguous_sentences"], 0)

    def test_special_characters_in_content(self):
        """Test handling of special characters."""
        discussion = {
            "id": 301,
            "content": "The UI should be simpler! @#$% Make it faster??? No..."
        }
        report = self.detector.analyze_discussion(discussion)
        
        self.assertGreater(report["total_sentences"], 0)

    def test_unicode_content(self):
        """Test handling of unicode characters."""
        discussion = {
            "id": 302,
            "content": "The UI should be simpler. 日本語テキスト。Make it faster. 🚀"
        }
        report = self.detector.analyze_discussion(discussion)
        
        self.assertGreater(report["total_sentences"], 0)

    def test_mixed_case_keywords(self):
        """Test keywords with mixed case."""
        discussion = {
            "id": 303,
            "content": "The UI should be SiMpLeR for users."
        }
        report = self.detector.analyze_discussion(discussion)
        
        self.assertGreater(report["ambiguous_sentences"], 0)

    def test_quoted_keywords(self):
        """Test keywords within quoted text."""
        discussion = {
            "id": 304,
            "content": 'The requirement states "simpler interface" is needed.'
        }
        report = self.detector.analyze_discussion(discussion)
        
        self.assertGreater(report["ambiguous_sentences"], 0)


def run_tests_with_metrics():
    """Run all tests and compute evaluation metrics."""
    # Create test suite
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # Add all test cases
    suite.addTests(loader.loadTestsFromTestCase(TestAmbiguityDetector))
    suite.addTests(loader.loadTestsFromTestCase(TestRegressionCases))
    suite.addTests(loader.loadTestsFromTestCase(TestEdgeCases))
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # Calculate metrics
    total_tests = result.testsRun
    failures = len(result.failures)
    errors = len(result.errors)
    successes = total_tests - failures - errors
    
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)
    print(f"Total Tests: {total_tests}")
    print(f"Passed: {successes}")
    print(f"Failed: {failures}")
    print(f"Errors: {errors}")
    print(f"Success Rate: {(successes/total_tests*100):.1f}%")
    print("="*60 + "\n")
    
    # Report detailed metrics
    metrics = {
        "total_tests": total_tests,
        "passed": successes,
        "failed": failures,
        "errors": errors,
        "success_rate": f"{(successes/total_tests*100):.1f}%",
        "edge_case_coverage": True,
        "nested_content_coverage": True,
        "keyword_detection_accuracy": True
    }
    
    return result, metrics


if __name__ == "__main__":
    result, metrics = run_tests_with_metrics()
    sys.exit(0 if result.wasSuccessful() else 1)
