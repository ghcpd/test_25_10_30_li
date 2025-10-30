"""
Main Processor Script for Team Design Discussion Analysis

This script reads team discussions from JSON, analyzes them for ambiguity,
and generates comprehensive reports.
"""

import json
import sys
from pathlib import Path
from typing import List, Dict, Any
from ambiguity_detector import AmbiguityDetector


def load_discussions(json_file: str) -> List[Dict[str, Any]]:
    """
    Load discussions from a JSON file.

    Args:
        json_file: Path to the JSON file containing discussions

    Returns:
        List of discussion objects
    """
    try:
        with open(json_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        # Extract discussions from the JSON structure
        if isinstance(data, dict) and "team_discussions" in data:
            return data["team_discussions"]
        elif isinstance(data, list):
            return data
        else:
            raise ValueError("Invalid JSON structure. Expected 'team_discussions' key or list.")
    
    except FileNotFoundError:
        print(f"Error: File '{json_file}' not found.")
        sys.exit(1)
    except json.JSONDecodeError as e:
        print(f"Error: Invalid JSON file: {e}")
        sys.exit(1)


def process_discussions(json_file: str, output_file: str = None) -> Dict[str, Any]:
    """
    Process discussions and generate analysis report.

    Args:
        json_file: Path to input JSON file
        output_file: Optional path to save the report JSON

    Returns:
        Complete analysis result including reports and statistics
    """
    # Load discussions
    discussions = load_discussions(json_file)
    print(f"Loaded {len(discussions)} discussions.")

    # Analyze discussions
    detector = AmbiguityDetector()
    reports = detector.analyze_discussions(discussions)
    statistics = detector.get_statistics(reports)

    # Build result
    result = {
        "metadata": {
            "total_discussions": len(discussions),
            "analysis_tool": "ambiguity_detector",
            "version": "1.0"
        },
        "statistics": statistics,
        "reports": reports
    }

    # Save report if output file specified
    if output_file:
        output_path = Path(output_file)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(result, f, indent=2)
        
        print(f"Report saved to: {output_file}")

    return result


def print_summary(result: Dict[str, Any]):
    """
    Print a summary of the analysis results.

    Args:
        result: Analysis result dictionary
    """
    stats = result["statistics"]
    
    print("\n" + "="*60)
    print("AMBIGUITY ANALYSIS SUMMARY")
    print("="*60)
    print(f"Total Discussions Analyzed: {stats['total_discussions']}")
    print(f"Total Sentences: {stats['total_sentences']}")
    print(f"Ambiguous Sentences Detected: {stats['total_ambiguous_sentences']}")
    print(f"Discussions with Ambiguity: {stats['discussions_with_ambiguity']}")
    print(f"Coverage: {stats['coverage']}")
    print(f"Ambiguity Rate: {stats['ambiguity_rate']}")
    print("\nAmbiguity Types Detected:")
    for amb_type, count in stats['ambiguity_types'].items():
        print(f"  - {amb_type}: {count}")
    print("="*60 + "\n")


def print_detailed_report(result: Dict[str, Any], include_all: bool = False):
    """
    Print detailed report with findings per discussion.

    Args:
        result: Analysis result dictionary
        include_all: If True, print all discussions; else only those with ambiguity
    """
    reports = result["reports"]
    
    print("DETAILED FINDINGS BY DISCUSSION")
    print("="*60)
    
    for report in reports:
        if not include_all and report["ambiguous_sentences"] == 0:
            continue
        
        print(f"\nDiscussion ID: {report['discussion_id']}")
        print(f"  Total Sentences: {report['total_sentences']}")
        print(f"  Ambiguous Sentences: {report['ambiguous_sentences']}")
        
        if report['findings']:
            print("  Findings:")
            for i, finding in enumerate(report['findings'], 1):
                print(f"    {i}. Sentence: \"{finding['sentence']}\"")
                print(f"       Type: {finding['ambiguity_type']}")
                print(f"       Prompt: {finding['clarification_prompt']}")
        
        print()


if __name__ == "__main__":
    # Default file paths
    input_file = "team_discussions.json"
    output_file = "ambiguity_report.json"
    
    # Allow command line arguments
    if len(sys.argv) > 1:
        input_file = sys.argv[1]
    if len(sys.argv) > 2:
        output_file = sys.argv[2]
    
    # Process discussions
    result = process_discussions(input_file, output_file)
    
    # Print results
    print_summary(result)
    print_detailed_report(result, include_all=False)
