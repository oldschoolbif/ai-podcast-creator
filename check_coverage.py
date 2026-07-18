"""Quick script to check current coverage."""
import xml.etree.ElementTree as ET
from pathlib import Path

if Path("coverage.xml").exists():
    tree = ET.parse("coverage.xml")
    root = tree.getroot()
    line_rate = float(root.attrib.get("line-rate", 0))
    branch_rate = float(root.attrib.get("branch-rate", 0))
    lines_covered = int(root.attrib.get("lines-covered", 0))
    lines_valid = int(root.attrib.get("lines-valid", 0))
    
    print("=" * 70)
    print("COVERAGE REPORT")
    print("=" * 70)
    print(f"Overall Coverage: {line_rate * 100:.2f}%")
    print(f"  Lines: {lines_covered}/{lines_valid} ({line_rate * 100:.2f}%)")
    print(f"  Branches: {branch_rate * 100:.2f}%")
    print(f"  Target: 80.00%")
    print(f"  Remaining: {(0.80 - line_rate) * 100:.2f} percentage points")
    print("=" * 70)
    print(f"HTML Report: htmlcov/index.html")
    print(f"XML Report: coverage.xml")
else:
    print("No coverage.xml found. Run generate_coverage.py first.")

