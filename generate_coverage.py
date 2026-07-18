"""
Generate coverage report with progress tracking and timeout protection.
This script avoids hangs by running tests in batches and showing progress.
"""
import subprocess
import sys
import time
from pathlib import Path

def run_with_progress(cmd, description, batch_size=10):
    """Run pytest with progress tracking and timeout."""
    print(f"\n{'='*70}")
    print(f"  {description}")
    print('='*70)
    print(f"Command: {' '.join(cmd)}")
    print()
    
    # Use subprocess.run with timeout instead of Popen to avoid hangs
    # This ensures the process actually completes or times out
    overall_timeout = 1800  # 30 minutes max for entire test suite
    
    try:
        result = subprocess.run(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            timeout=overall_timeout,
            bufsize=1,  # Line buffered
            universal_newlines=True
        )
        
        # Print output
        if result.stdout:
            print(result.stdout)
        
        return result.returncode == 0
        
    except subprocess.TimeoutExpired:
        print(f"\n[ERROR] Test suite timed out after {overall_timeout}s")
        print("This usually means a test is hanging. Check for:")
        print("  - Tests waiting for network/subprocess calls")
        print("  - Tests with infinite loops")
        print("  - Tests waiting for locks or resources")
        return False
    except KeyboardInterrupt:
        print("\n[INTERRUPTED] Interrupted by user")
        return False


def main():
    """Generate coverage report."""
    print("\n" + "="*70)
    print("  AI PODCAST CREATOR - COVERAGE REPORT GENERATION")
    print("="*70)
    
    # Step 1: Collect tests first (quick, no hangs)
    print("\n[Step 1/4] Collecting tests...")
    result = subprocess.run(
        ["pytest", "--collect-only", "-q"],
        capture_output=True,
        text=True,
        timeout=60
    )
    
    if result.returncode != 0:
        print("[ERROR] Failed to collect tests")
        print(result.stderr)
        return 1
    
    # Count tests
    test_count = result.stdout.count(" <")  # Approximate count
    print(f"[OK] Found approximately {test_count} tests")
    
    # Step 2: Clean previous coverage data
    print("\n[Step 2/4] Cleaning previous coverage data...")
    for path in [".coverage", ".coverage.*", "htmlcov"]:
        import glob
        for file in glob.glob(str(Path(path))):
            try:
                Path(file).unlink(missing_ok=True) if Path(file).is_file() else None
            except:
                pass
    
    # Step 3: Run tests with coverage in batches
    print("\n[Step 3/4] Running tests with coverage...")
    print("Using timeouts and progress tracking to avoid hangs...")
    
    # Run with coverage, excluding slow/e2e tests first
    # NOTE: We override pytest.ini's -q flag with -v for progress visibility
    # NOTE: We add --override-ini to ignore the -q from pytest.ini
    cmd = [
        "pytest",
        "--override-ini", "addopts=",  # Override pytest.ini's addopts (removes -q)
        "--cov=src",
        "--cov-report=term-missing",
        "--cov-report=html",
        "--cov-report=xml",
        "-v",  # Verbose for progress (overrides -q from pytest.ini)
        "-m", "not slow and not e2e",  # Skip slow tests initially
        "--tb=short",
        "--timeout=600",  # 10 min per test max (some tests are slow)
        "--maxfail=50",  # Continue on failures
        "--durations=10",  # Show 10 slowest tests
        "tests/"
    ]
    
    success = run_with_progress(cmd, "Running fast tests with coverage")
    
    # Step 4: Generate summary
    print("\n[Step 4/4] Generating coverage summary...")
    
    if Path("coverage.xml").exists():
        # Parse coverage XML
        import xml.etree.ElementTree as ET
        try:
            tree = ET.parse("coverage.xml")
            root = tree.getroot()
            line_rate = float(root.attrib.get("line-rate", 0))
            branch_rate = float(root.attrib.get("branch-rate", 0))
            lines_covered = int(root.attrib.get("lines-covered", 0))
            lines_valid = int(root.attrib.get("lines-valid", 0))
            
            print("\n" + "="*70)
            print("  COVERAGE SUMMARY")
            print("="*70)
            print(f"Overall Coverage: {line_rate * 100:.2f}%")
            print(f"  Lines: {lines_covered}/{lines_valid} ({line_rate * 100:.2f}%)")
            print(f"  Branches: {branch_rate * 100:.2f}%")
            print(f"  Target: 80.00%")
            print(f"  Remaining: {(0.80 - line_rate) * 100:.2f} percentage points")
            print("="*70)
            print(f"\n[HTML Report] htmlcov/index.html")
            print(f"[XML Report] coverage.xml")
            
        except Exception as e:
            print(f"[WARNING] Could not parse coverage XML: {e}")
    else:
        print("[WARNING] No coverage.xml found - tests may not have run")
    
    print("\n" + "="*70)
    print("  COVERAGE GENERATION COMPLETE")
    print("="*70)
    
    return 0 if success else 1


if __name__ == "__main__":
    sys.exit(main())

