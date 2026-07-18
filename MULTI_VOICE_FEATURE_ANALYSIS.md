# Multi-Voice Podcast Feature Analysis

## Overview
Supporting 2 voices in a single podcast episode where:
- Script format shows two different speaker names (e.g., "ALICE: Hello" / "BOB: Hi there")
- Each speaker gets a different TTS voice
- Waveform visualization works across the combined audio
- Two separate avatar videos with lip-sync (one per speaker)
- Final video displays both avatars (side-by-side or split screen)

---

## Current Architecture Analysis

### 1. Script Parser (`src/core/script_parser.py`)
**Current State:**
- Parses script text and extracts music cues `[MUSIC: ...]`
- Returns single `text` field with all dialogue combined
- No speaker distinction or parsing

**Required Changes:**
- **MODERATE** complexity
- Parse speaker names from script format (e.g., `"ALICE: dialogue"` or `"BOB: dialogue"`)
- Split text into segments with speaker assignments
- Track character positions and timing for each speaker
- Return structured data: `[{"speaker": "ALICE", "text": "...", "position": 0}, ...]`

**Effort:** ~2-3 hours
- Add regex pattern for speaker detection
- Implement speaker-segment splitting logic
- Update return structure with speaker metadata
- Handle edge cases (dialogue without speaker tags, nested quotes)

---

### 2. TTS Engine (`src/core/tts_engine.py`)
**Current State:**
- Single voice generation per instance
- Config specifies one voice: `config["character"]["name"]` and `config["tts"]["voice"]`
- `generate(text, output_path)` generates single audio file
- Supports multiple engines (gTTS, Coqui, ElevenLabs, Azure, Piper, pyttsx3)

**Required Changes:**
- **HIGH** complexity
- Support multiple voices per TTS engine instance
- Generate separate audio tracks for each speaker
- Each speaker needs different voice configuration
- Must maintain timing/positioning information
- **Key Challenge:** Some TTS engines (gTTS, ElevenLabs) support voice selection, others need separate model instances (Coqui)

**Implementation Options:**
1. **Option A:** Generate tracks sequentially, track timestamps
   - Generate Speaker 1 audio, note duration
   - Generate Speaker 2 audio, note duration
   - Return tracks with timing info: `[{"speaker": "ALICE", "audio_path": ..., "start_time": 0.0, "duration": 5.2}, ...]`

2. **Option B:** Generate tracks in parallel (faster but more complex)
   - Spawn multiple TTS instances
   - Generate tracks concurrently
   - Synchronize and merge

**Effort:** ~8-12 hours
- Extend `TTSEngine` to support per-speaker voice configs
- Modify `generate()` to handle speaker-segmented text
- Implement voice switching per speaker
- Add timestamp tracking for each segment
- Test with each TTS engine (voice selection varies)

**Voice Configuration Example:**
```yaml
characters:
  - name: "ALICE"
    voice_type: "elevenlabs"
    voice_id: "voice_abc123"
  - name: "BOB"  
    voice_type: "coqui"
    model: "tts_models/en/vctk/vits"
    speaker_id: "p225"
```

---

### 3. Audio Mixer (`src/core/audio_mixer.py`)
**Current State:**
- Mixes single voice track with background music
- `mix(voice_path, music_path, music_start_offset)`
- Uses pydub for audio manipulation
- Simple ducking (reduces music volume during speech)

**Required Changes:**
- **MODERATE** complexity
- Merge multiple voice tracks sequentially with proper timing
- Each speaker's audio must be positioned at correct timestamp
- Mix combined voice tracks with background music
- Preserve audio quality and synchronization

**Implementation:**
- New method: `mix_multiple_voices(voice_segments, music_path)`
- Load all voice tracks
- Concatenate with proper spacing (or overlap handling)
- Apply crossfades between speakers (optional, for smoother transitions)
- Mix with background music as before

**Effort:** ~4-6 hours
- Extend `AudioMixer` to handle multiple voice segments
- Implement sequential audio concatenation with timing
- Add crossfade logic for smooth transitions (optional)
- Ensure proper synchronization (critical for lip-sync)

**Example Flow:**
```python
# voice_segments = [
#   {"speaker": "ALICE", "audio_path": ..., "start_time": 0.0, "duration": 5.2},
#   {"speaker": "BOB", "audio_path": ..., "start_time": 5.2, "duration": 3.8},
# ]
mixed_audio = mixer.mix_multiple_voices(voice_segments, music_path)
```

---

### 4. Avatar Generator (`src/core/avatar_generator.py`)
**Current State:**
- Generates single avatar video from single audio file
- Uses single source image: `config["avatar"]["source_image"]`
- Supports Wav2Lip, SadTalker, D-ID engines
- `generate(audio_path)` returns single avatar video

**Required Changes:**
- **MODERATE-HIGH** complexity
- Generate separate avatar videos for each speaker
- Each speaker needs different source image
- Each avatar video must be synced to its respective audio segment
- **Key Challenge:** Avatars need to be generated from segmented audio, but timing must align with final mixed audio

**Implementation:**
- Extend `AvatarGenerator` to support per-speaker configs
- New method: `generate_multiple(voice_segments, character_configs)`
- Generate avatar video for each speaker's audio segment
- Track which avatar should be "active" at each timestamp
- Return multiple avatar videos with timing metadata

**Effort:** ~6-8 hours
- Modify `generate()` to accept per-speaker source images
- Generate multiple avatar videos (one per speaker)
- Handle timing metadata for avatar switching
- Ensure avatar videos match their audio segment durations exactly

**Configuration Example:**
```yaml
characters:
  - name: "ALICE"
    avatar:
      source_image: "path/to/alice_face.jpg"
      engine: "wav2lip"
  - name: "BOB"
    avatar:
      source_image: "path/to/bob_face.jpg"
      engine: "sadtalker"
```

---

### 5. Video Composer (`src/core/video_composer.py`)
**Current State:**
- Composes single avatar video with background and visualization
- Supports: avatar-only, avatar+background, avatar+background+visualization
- Uses FFmpeg filter_complex for overlays
- Single avatar is centered on screen

**Required Changes:**
- **HIGH** complexity
- Compose two avatar videos simultaneously
- Position avatars side-by-side or split screen
- Switch between avatars based on who is speaking (or show both)
- Synchronize avatar video switching with audio timing
- Handle cases where speakers overlap (if supported)

**Implementation Options:**

**Option A: Side-by-Side (Both Always Visible)**
- Position avatar 1 on left, avatar 2 on right
- Both avatars visible throughout, but only active speaker's mouth moves
- Simpler but less realistic (inactive avatar stays static)

**Option B: Split Screen with Active Speaker Highlight**
- Show both avatars, but highlight/scale active speaker
- Transition between speakers with smooth cuts
- More dynamic but requires precise timing

**Option C: Single Avatar at a Time (Switch on Speaker Change)**
- Show only the active speaker's avatar
- Switch between avatars when speaker changes
- Most realistic, but requires smooth transitions

**FFmpeg Filter Complexity:**
- Current: 3-4 filter chains (background, avatar, visualization)
- Multi-voice: 6-8 filter chains (background, avatar1, avatar2, transitions, visualization)
- Need to handle audio synchronization across multiple video tracks

**Effort:** ~10-15 hours
- Design layout system (side-by-side vs split screen)
- Implement FFmpeg filter_complex for two avatars
- Add transition logic between speakers
- Synchronize video switching with audio timing
- Handle edge cases (rapid speaker changes, overlapping speech)

**Example FFmpeg Filter (Side-by-Side):**
```ffmpeg
[0:v]scale=...background...
[1:v]scale=480:640[avatar1]
[2:v]scale=480:640[avatar2]
[avatar1]pad=960:640:0:0[left]
[avatar2]pad=960:640:480:0[right]
[left][right]overlay=0:0[avatars]
[background][avatars]overlay=...final...
```

---

### 6. Audio Visualizer (`src/core/audio_visualizer.py`)
**Current State:**
- Generates visualization from single audio file
- Works with final mixed audio (voice + music)
- Waveform reacts to combined audio amplitude

**Required Changes:**
- **LOW** complexity
- Already works correctly! ✅
- Waveform visualization reads the final mixed audio file
- Since voices are mixed before visualization, it naturally reacts to both speakers
- No changes needed

**Effort:** 0 hours (already compatible)

---

## Overall Pipeline Changes

### Current Pipeline:
1. Parse script → single text
2. Generate TTS → single voice audio
3. Mix audio → voice + music
4. Generate avatar → single avatar video
5. Compose video → avatar + background + visualization

### New Multi-Voice Pipeline:
1. Parse script → **segmented text with speaker assignments**
2. Generate TTS → **multiple voice audio tracks** (one per speaker)
3. Mix multiple voices → **concatenate voice tracks** with timing
4. Mix audio → combined voices + music
5. Generate avatars → **multiple avatar videos** (one per speaker, from their audio segments)
6. **Generate visualization** → from final mixed audio (works as-is)
7. Compose video → **two avatars** + background + visualization with **speaker switching logic**

---

## Design Considerations

### Script Format Options

**Option 1: Speaker Tags (Recommended)**
```
ALICE: Hello everyone, welcome to the podcast.
BOB: Thanks for having me, Alice.
ALICE: Today we'll discuss AI.
```
- Simple regex parsing
- Clear speaker identification
- Easy to edit manually

**Option 2: Markdown-style**
```markdown
### ALICE
Hello everyone, welcome to the podcast.

### BOB
Thanks for having me, Alice.
```
- More structured
- Better for longer dialogues
- Requires markdown parser

**Option 3: YAML/Markdown Hybrid**
```yaml
dialogue:
  - speaker: ALICE
    text: "Hello everyone, welcome to the podcast."
  - speaker: BOB
    text: "Thanks for having me, Alice."
```
- Most structured
- Requires YAML parser
- Less user-friendly for script writing

**Recommendation:** Start with Option 1 (speaker tags), easiest to implement and use.

---

### Avatar Positioning & Layout

**Option A: Side-by-Side (Simplest)**
- Avatar 1: Left side (30% width)
- Avatar 2: Right side (30% width)
- Center space for visualization or background
- Both avatars always visible
- **Pros:** Simple, no switching logic needed
- **Cons:** Static inactive avatars look odd

**Option B: Single Avatar at a Time (Most Realistic)**
- Show only active speaker
- Smooth fade/transition between speakers
- Full screen or center position
- **Pros:** Most realistic, natural focus
- **Cons:** More complex timing logic, transitions

**Option C: Picture-in-Picture**
- Primary speaker: Large (70% width)
- Secondary speaker: Small thumbnail (30% width)
- Switch which is primary based on active speaker
- **Pros:** Shows both speakers, dynamic focus
- **Cons:** Complex layout management

**Recommendation:** Start with Option B (single avatar switching) for MVP, easiest to implement and most realistic.

---

### Timing & Synchronization Challenges

**Critical Issues:**
1. **Avatar Video Duration Mismatch**
   - Avatar videos are generated from individual speaker audio segments
   - Final video uses combined audio
   - Avatars must be positioned correctly in final timeline

2. **Speaker Transition Timing**
   - When does Speaker 1 stop talking?
   - When does Speaker 2 start?
   - Need precise timestamps for smooth transitions

3. **Audio-Video Sync**
   - Each avatar video is synced to its audio segment
   - Final video uses combined audio
   - Must ensure avatar switching matches audio transitions exactly

**Solution Approach:**
- Generate avatars from individual audio segments (preserves lip-sync)
- Track exact timestamps for each segment in final mixed audio
- Use FFmpeg `overlay` with precise timing: `overlay=x:y:enable='between(t,start,end)'`
- Add silence/padding between segments if needed for smooth transitions

---

## Effort Estimation

| Component | Complexity | Effort | Priority |
|-----------|------------|--------|----------|
| Script Parser | MODERATE | 2-3 hours | High |
| TTS Engine | HIGH | 8-12 hours | Critical |
| Audio Mixer | MODERATE | 4-6 hours | High |
| Avatar Generator | MODERATE-HIGH | 6-8 hours | Critical |
| Video Composer | HIGH | 10-15 hours | Critical |
| Audio Visualizer | LOW | 0 hours | N/A (already works) |
| CLI Integration | MODERATE | 3-4 hours | Medium |
| Testing & Refinement | HIGH | 6-8 hours | Critical |
| **TOTAL** | **HIGH** | **39-56 hours** | **~1-2 weeks** |

---

## Complexity Assessment

### Technical Complexity: **HIGH** ⚠️

**Why:**
1. **Multiple Moving Parts:** Script parsing, dual TTS generation, audio mixing, dual avatar generation, complex video composition
2. **Synchronization Critical:** Audio-video sync must be frame-accurate for lip-sync
3. **FFmpeg Complexity:** Filter chains become significantly more complex with two video inputs
4. **Timing Logic:** Need precise timestamp tracking throughout pipeline
5. **Edge Cases:** Speaker transitions, overlapping speech (if supported), empty segments

### Design Complexity: **MODERATE** ⚠️

**Decisions Needed:**
1. Script format choice (recommend speaker tags)
2. Avatar layout strategy (recommend single avatar switching)
3. Transition style (fade vs cut vs overlap)
4. How to handle speaker labels (on-screen text or implicit)

### Integration Complexity: **MODERATE** ⚠️

- Need to update CLI interface for multi-character config
- Configuration file structure needs extension
- Backward compatibility with single-voice mode
- Testing requires multi-speaker scripts

---

## Risk Assessment

### High Risk Areas:
1. **Audio-Video Synchronization** 🔴
   - If timing is off, lip-sync breaks
   - FFmpeg filter timing must be precise
   - Mitigation: Extensive testing with known-good test cases

2. **TTS Voice Switching** 🟡
   - Some engines may not support easy voice switching
   - May need multiple TTS engine instances
   - Mitigation: Start with engines that support voice selection (ElevenLabs, Coqui)

3. **Avatar Video Generation Performance** 🟡
   - Generating two avatars doubles processing time
   - May need parallel processing or optimization
   - Mitigation: Generate avatars in parallel if possible

### Medium Risk Areas:
1. **FFmpeg Filter Complexity** 🟡
   - Complex filter chains can be fragile
   - Hard to debug when something goes wrong
   - Mitigation: Incremental development, test each filter step

2. **Script Parsing Edge Cases** 🟢
   - What if speaker tag is missing?
   - What if dialogue spans multiple paragraphs?
   - Mitigation: Clear format spec, validation logic

---

## Implementation Phases

### Phase 1: MVP (Core Functionality)
**Goal:** Two voices with basic side-by-side avatars
- [ ] Extend script parser for speaker tags
- [ ] Modify TTS engine for dual voice generation
- [ ] Update audio mixer for multiple voice tracks
- [ ] Generate two avatar videos
- [ ] Basic side-by-side video composition
- **Effort:** ~25-30 hours

### Phase 2: Polish (Transitions & Layout)
**Goal:** Smooth transitions and better layout options
- [ ] Add fade transitions between speakers
- [ ] Implement single-avatar switching mode
- [ ] Add on-screen speaker labels (optional)
- [ ] Improve timing precision
- **Effort:** ~10-15 hours

### Phase 3: Advanced (Overlap & Optimization)
**Goal:** Overlapping speech and performance optimization
- [ ] Support overlapping dialogue (both speakers at once)
- [ ] Parallel avatar generation
- [ ] Optimize FFmpeg filters for performance
- [ ] Add more layout options
- **Effort:** ~5-10 hours

---

## Configuration Schema

### New Config Structure:
```yaml
characters:
  - name: "ALICE"
    voice:
      engine: "elevenlabs"
      voice_id: "voice_abc123"
    avatar:
      source_image: "path/to/alice.jpg"
      engine: "wav2lip"
  
  - name: "BOB"
    voice:
      engine: "coqui"
      model: "tts_models/en/vctk/vits"
      speaker_id: "p225"
    avatar:
      source_image: "path/to/bob.jpg"
      engine: "sadtalker"

avatar_layout:
  mode: "switching"  # or "side_by_side" or "picture_in_picture"
  transition: "fade"  # or "cut"
  transition_duration: 0.5  # seconds
```

---

## Testing Strategy

### Unit Tests:
- Script parser with various formats
- TTS engine voice switching
- Audio mixer concatenation
- Avatar generator with multiple sources

### Integration Tests:
- End-to-end pipeline with 2-voice script
- Verify audio synchronization
- Verify video timing
- Verify lip-sync accuracy

### Edge Cases:
- Single speaker dialogue (falls back to single-voice mode)
- Rapid speaker changes
- Very short dialogue segments
- Missing speaker tags (handling)

---

## Recommendation

**Feasibility:** ✅ **YES - Highly Feasible**

**Difficulty:** ⚠️ **MODERATE-HIGH** (complex but achievable)

**Timeline:** **1-2 weeks** for MVP, **2-3 weeks** for polished version

**Approach:**
1. Start with Phase 1 (MVP) to validate core concept
2. Use simple script format (speaker tags)
3. Use single-avatar switching (simpler than side-by-side)
4. Test extensively with known-good examples
5. Iterate based on feedback

**Key Success Factors:**
- Precise timestamp tracking throughout pipeline
- Careful FFmpeg filter design for synchronization
- Testing with real dialogue samples
- Incremental development (don't try to do everything at once)

---

## Alternative: Simpler Approach (If MVP Too Complex)

**Two-Pass Generation:**
1. Generate two separate single-voice podcasts
2. Use video editing tools to combine them
3. **Effort:** ~2-3 hours (manual workflow, not automated)

This would be a temporary solution while developing the full multi-voice pipeline.

---

## Questions to Answer Before Implementation:

1. **Script Format:** What exact format do you prefer? (Recommend speaker tags)
2. **Avatar Layout:** Side-by-side, switching, or picture-in-picture?
3. **Transition Style:** Fade, cut, or instant switch?
4. **Voice Selection:** Which TTS engines will be used? (Affects implementation)
5. **Overlapping Speech:** Should we support both speakers talking simultaneously?

