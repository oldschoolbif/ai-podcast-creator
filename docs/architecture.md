
# AI_Podcast_Creator – Architecture

## 1. Purpose & Context

- **High-level goal:** Generate talking-head / podcast-style video from input audio.
- **Role in the larger system ("The Talking Heads"):**
  - Asset generation and orchestration for podcast-style video, including audio, viseme, animation, and final composition.
- **Main inputs:**
  - Text scripts, audio files (WAV/MP3), configuration files.
- **Main outputs:**
  - Rendered video (MP4), viseme timelines, animation assets, metadata.

---

## 2. High-Level Pipeline

1. **Script Ingestion**
   - Reads text scripts from user or file input.
2. **Audio Generation (TTS)**
   - Converts script to speech using selected TTS engine (Coqui, ElevenLabs, Azure, Piper).
3. **Music Generation**
   - Generates background music from script cues using MusicGen or similar.
4. **Mixing**
   - Combines narration and music, applies ducking and mixing.
5. **Viseme Generation**
   - Extracts viseme (mouth shape) timing from audio using SadTalker, Wav2Lip, or custom models.
6. **Animation / Rigging**
   - Maps visemes to avatar facial rig and animates talking head.
7. **Video Composition**
   - Renders final video with backgrounds, overlays, and exports as MP4.
8. **Output & Storage**
   - Saves video and related assets to output directories.

---

## 3. Codebase Structure

- `src/`
  - Main source code, organized by:
    - `cli/`: Command-line interface logic.
    - `core/`: Core pipeline logic and orchestration.
    - `models/`: Model definitions and wrappers.
    - `utils/`: Utility functions and helpers.
    - `assets/`, `gui/`: (If present) GUI and asset management.
- `scripts/`
  - Helper scripts for testing, coverage, evaluation, and GPU setup.
- `config.yaml` & related config files
  - Main configuration for engines, paths, and options.
- `tests/`
  - All test suites: unit, integration, mutation, performance, e2e.
- `Creations/`
  - Stores generated scripts, configs, and media outputs.
- `data/`
  - Caches, models, and intermediate files.
- `external/`
  - Third-party integrations (e.g., Wav2Lip).
- `ADL/`
  - Architecture decision logs and implementation summaries.
- `faces/`, `models/`
  - Avatar assets and model weights.

---

## 4. Key Modules & Responsibilities

- **CLI (`src/cli/`)**
  - Entry point for creating podcasts, listing outputs, checking status.
- **Core Pipeline (`src/core/`)**
  - Orchestrates TTS, music, viseme, animation, and composition.
- **TTS Engines (`src/models/` or engine-specific modules)**
  - Handles text-to-speech conversion.
- **Music Generation**
  - Integrates MusicGen or other AI music tools.
- **Viseme/Animation (`external/Wav2Lip/`, SadTalker integration)**
  - Maps audio to viseme and drives avatar animation.
- **Video Composer**
  - Combines all assets into final video.
- **Config Management**
  - Loads and validates configuration from YAML files.
- **Testing (`tests/`)**
  - Ensures coverage and correctness across all pipeline stages.

  ## 4. Pipeline Implementation Map

The table below maps each conceptual pipeline stage to the concrete modules in this repo.

| Stage | Modules / Files | Key Functions / Classes | Status | Notes |
|-------|-----------------|-------------------------|--------|-------|
| Script ingestion / parsing | `src/core/script_parser.py` | `ScriptParser.parse()`, `parse_file()`, `validate_script()` | ✅ Implemented | Parses markdown-style scripts, extracts text and `[MUSIC: ...]` cues, returns structured dict of text, music_cues, metadata. |
| Audio generation (TTS) | `src/core/tts_engine.py` | `TTSEngine.generate()`, `_generate_gtts()`, `_generate_coqui()`, `_generate_elevenlabs()`, `_generate_edge()`, `_generate_pyttsx3()` | ✅ Implemented | 6 engines supported (gTTS, Coqui, ElevenLabs, Azure, pyttsx3, Edge-TTS). GPU acceleration for Coqui. Cache via MD5 of text + engine + params. |
| Music generation | `src/core/music_generator.py` | `MusicGenerator.generate()`, `_generate_musicgen()`, `_generate_mubert()`, `_select_from_library()` | ⚠️ Partial | MusicGen path implemented with GPU; Mubert API + library selection are stubbed / TODO. |
| Audio mixing (voice + music) | `src/core/audio_mixer.py` | `AudioMixer.mix()`, `_apply_ducking()` | ✅ Implemented | pydub-based mixing. Handles offset, looping, simple ducking (fixed 15dB reduction). Future work: VAD-based ducking. |
| Visualization (waveform / spectrum) | `src/core/audio_visualizer.py` | `AudioVisualizer.generate_visualization()`, `_generate_*_frames_streaming_chunked()` | ✅ Implemented | Streaming, chunked visual generation (waveform, spectrum, circular, particles) with rich visual config and chroma key options. |
| Avatar generation (talking head) | `src/core/avatar_generator.py` | `AvatarGenerator.generate()`, `_generate_wav2lip()`, `_generate_sadtalker()`, `_generate_did()`, `_create_fallback_video()` | ✅ Implemented | Integrates Wav2Lip, SadTalker, and D-ID. Uses face detection/landmarks and a fallback chain ending in static image + audio. |
| Face generation (AI faces) | `src/core/face_generator.py` | `FaceGenerator.generate()` | ⚠️ Partial | Stable Diffusion–based AI face generation. Implementation exists but needs deeper review and alignment with avatar pipeline. |
| Video composition / final output | `src/core/video_composer.py` | `VideoComposer.compose()`, `_compose_*()`, `_overlay_visualization_on_avatar()` | ✅ Implemented | FFmpeg-based, multiple composition modes (audio-only, viz-only, avatar+bg+viz). NVENC with CPU fallback and quality presets. |
| CLI / orchestration | `src/cli/main.py` | `create()`, `generate_face()`, `list()`, `init()`, `cleanup()`, `status()` | ✅ Implemented | Typer CLI orchestration. Handles chunking, presets, audio-only mode, progress display, metrics. |
| Database / metadata | `src/models/database.py` | `Podcast`, `MusicCue`, `init_db()`, `get_session()` | ✅ Implemented (optional) | SQLAlchemy models for podcast runs and music cues. Optional; CLI can operate without DB but design anticipates richer metadata tracking. |
| Lip-sync (Wav2Lip layer) | `src/core/avatar_generator.py` + external Wav2Lip repo | `_generate_wav2lip()` and external `inference.py` | ✅ Implemented (external dep) | Wav2Lip invoked via subprocess with GPU acceleration. Relies on external repo + `models/wav2lip_gan.pth`. Face detection mandatory for quality. |

### 4.1 Known Gaps and TODOs

- **Music generator completeness**
  - Implement Mubert API flow and library-based selection paths.
  - Document rate limits and licensing constraints.
- **Audio ducking intelligence**
  - Replace fixed 15dB reduction with voice-activity–aware ducking.
  - Consider using existing VAD libraries (e.g., WebRTC VAD) in a pluggable way.
- **Face generator review**
  - Align `FaceGenerator.generate()` with avatar pipeline contracts.
  - Ensure SD model usage is configurable and properly cached.
- **External Wav2Lip dependency**
  - Document external repo requirement and version.
  - Add health checks / diagnostics when Wav2Lip is missing or misconfigured.
- **Database integration**
  - Clarify when DB is recommended vs optional.
  - Define future use for run history, error tracking, and caching metadata.
- **Web interface scope**
  - Define supported use cases for `src/gui/web_interface.py`.
  - Decide whether it should be a first-class frontend or an experimental path.


---

## 5. USD / Omniverse Integration

- **Note:** USD/Omniverse integration is not currently implemented in this project.  
  This section is reserved for future expansion if advanced animation or scene composition using USD/Omniverse is added.

---

## 6. External Dependencies & Integrations

- **TTS Engines:** Coqui, ElevenLabs, Azure, Piper (via API or local models).
- **Music Generation:** MusicGen (local or cloud).
- **Animation:** SadTalker, Wav2Lip, D-ID (external models/scripts).
- **Rendering:** FFmpeg, MoviePy (for video composition).
- **GPU Acceleration:** PyTorch (CUDA), NVIDIA GPU required for speedup.
- **Web/Desktop GUI:** Flask, PyQt, or similar (for graphical interfaces).
- **Other:** Docker (optional for deployment).

---

## 8. Open Questions & Roadmap

1. **Is Omniverse/USD integration currently active or planned for future releases?**  
   - Not in this project.
2. **Are there additional avatar systems or animation tools supported beyond SadTalker/Wav2Lip/D-ID?**  
   - Not yet, but there may be in the future.
3. **What is the preferred method for storing and versioning generated assets?**  
   - Not defined yet, but it needs to be defined.
4. **Are there any cloud integrations (e.g., S3, GCP) for asset storage or processing?**  
   - Not yet; good roadmap item.
5. **Is there a standard for viseme JSON schema or animation metadata?**  
   - Not yet, but we should adopt one.

---

## 4. Key Modules & Responsibilities

For each important module/file, list its job:

- `src/audio_ingest.py` – [responsibility]
- `src/viseme_generator.py` – [responsibility]
- `src/omniverse_bridge.py` – [responsibility]
- `scripts/run_pipeline.py` – [responsibility]
- etc.

This becomes a quick “who does what” map.

---

## 5. Configuration & Environments

- **Config files:** `.env`, `config/*.json`, `yaml` files, etc.
- **Environment variables that matter.**
- **Paths that might be machine-specific** (and how to avoid hardcoding them).
- Notes for local vs dev vs prod (if applicable).

---

## 6. External Dependencies & Integrations

- **Omniverse / Audio2Face:** how this repo talks to them.
- **Any cloud APIs:** storage, queues, model endpoints.
- **Any local tools:** ffmpeg, CUDA, Python libs, etc.

Include:
- URLs or brief notes on important external docs.
- Gotchas (e.g., “must run with CUDA 12.x”, “Omniverse Kit >= version X”).

---

## 7. Invariants, Safety & “Don’t Break These”

- The audio → viseme → animation pipeline must remain intact.
- Timing information (timestamps) must remain consistent through the stages.
- File naming & directory layout assumptions.
- Logging policy (from `ai-readme`).
- Any performance or GPU usage assumptions.

---

## 8. Open Questions / TODO

Keep a living list:

- [ ] Example: “Decide whether viseme generation should be its own service”
- [ ] Example: “Document USD actor path conventions from Omniverse side”
- [ ] etc.
