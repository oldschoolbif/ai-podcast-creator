# QA Next Steps - Reaching 80% Coverage

## Current Status
- **Overall Coverage:** 74.04% (3,371/4,553 lines)
- **Target:** 80.00% (3,642/4,553 lines)
- **Gap:** Need 271 more lines covered (5.96 percentage points)

## Files Below 80% Coverage (Priority Order)

### 🔴 Critical Priority (Most Impact)

1. **`models/database.py`** - 6.67% coverage
   - **Status:** Just added 17 new tests, but they may not have run in latest coverage report
   - **Missing:** ~30+ lines
   - **Action Needed:** Verify new tests are running and add any remaining gaps
   - **Impact:** Medium (small file, but very low coverage)

2. **`cli/main.py`** - 55.58% coverage  
   - **Status:** Just added 33 new tests in PR #59
   - **Missing:** ~400 lines (912 total lines)
   - **Action Needed:** Verify new tests improve coverage. May need additional edge cases.
   - **Impact:** High (large file, many uncovered paths)

3. **`core/avatar_generator.py`** - 56.72% coverage
   - **Status:** Has some tests, needs expansion
   - **Missing:** ~200+ lines
   - **Action Needed:** Expand coverage for error paths, D-ID API, Wav2Lip/SadTalker edge cases
   - **Impact:** High (large file with complex logic)

4. **`core/audio_visualizer.py`** - 59.31% coverage
   - **Status:** Has integration tests, needs unit test expansion
   - **Missing:** ~500+ lines
   - **Action Needed:** Expand coverage for waveform drawing, video encoding, FFmpeg error paths
   - **Impact:** Very High (largest file, many uncovered paths)

### 🟡 Medium Priority

5. **`utils/gpu_utils.py`** - 78.76% coverage
   - **Status:** Already close to 80%
   - **Missing:** ~20 lines
   - **Action Needed:** Small push to reach 80%
   - **Impact:** Low (already very close)

## Recommended Strategy to Reach 80%

### Option A: Focus on Largest Impact Files (Recommended)
**Target:** `audio_visualizer.py` + `avatar_generator.py` + `database.py`

1. **Verify database.py improvements** (Quick Win)
   - Check if the 17 new tests we added are actually running
   - Should give us ~30 lines

2. **Expand audio_visualizer.py** (Biggest Impact)
   - File has ~1500+ lines, 59.31% covered
   - Missing ~500+ lines
   - Focus on:
     - Waveform drawing edge cases
     - FFmpeg error handling paths
     - Video encoding failure scenarios
     - Chunked audio processing edge cases
   - **Estimated gain:** 100-150 lines

3. **Expand avatar_generator.py** (Medium Impact)
   - File has ~800+ lines, 56.72% covered
   - Missing ~200+ lines
   - Focus on:
     - D-ID API error paths
     - Wav2Lip subprocess error handling
     - SadTalker initialization failures
     - Fallback video creation paths
   - **Estimated gain:** 80-120 lines

**Total Estimated:** 210-300 lines → Should reach 80%+

### Option B: Focus on Multiple Smaller Files
**Target:** `cli/main.py` + `database.py` + `gpu_utils.py`

1. **Verify cli/main.py improvements**
   - The 33 new tests should help significantly
   - May need additional edge cases

2. **Complete database.py**
   - Verify and complete the 17 new tests

3. **Finish gpu_utils.py**
   - Small push to get from 78.76% to 80%

**Total Estimated:** 100-150 lines → May not be enough alone

## Immediate Next Steps

1. **✅ Verify PR #59 Impact**
   - Merge PR #59 and re-run coverage
   - See actual improvement from 33 cli/main.py tests + 17 database.py tests

2. **🎯 Choose Strategy**
   - After seeing PR #59 results, decide between Option A or B

3. **📝 Priority Files to Expand**
   - **If Option A:** Focus on `audio_visualizer.py` and `avatar_generator.py`
   - **If Option B:** Continue with `cli/main.py` and finish `database.py`

## Estimated Effort

- **Verify PR #59:** 5 minutes (wait for CI)
- **audio_visualizer.py expansion:** 2-3 hours (complex mocking)
- **avatar_generator.py expansion:** 1-2 hours (API mocking)
- **database.py completion:** 30 minutes (verify tests)

**Total:** 3-6 hours to reach 80%

