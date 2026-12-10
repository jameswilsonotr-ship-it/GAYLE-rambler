# GAYLE-rambler — Project Philosophy & Origin Specification

**Co-Authored by Bunny & Vesper via Gemini Spark**  
**Target Device:** Google Pixel 11 Pro (CPU / GPU / Tensor TPU + Private AICore / Astrea)  
**Umbrella Repository:** `https://github.com/jameswilsonotr-ship-it/GAYLE-rambler`

---

## Part 1: Project Origin & Requirements (From Beginning to End)

This project began with a clear goal: bring Google's **Rambler** natural voice dictation (filler-word removal, mid-sentence self-correction, context-aware punctuation, voice-first typing) and commercial **Wispr Flow**-class ergonomics into an open-source, user-owned Android ecosystem tailored for a **Google Pixel 11 Pro**.

### What We Audited & Forked
Rather than guessing at a single repo, we surveyed the December 2026 GitHub ecosystem and forked seven distinct, actively maintained repositories underneath `GAYLE-rambler` (`repos/`):
1. **`GAYLE-rambler-PixelBoard`** (`Akshayykadam/PixelBoard`) — Canonical Gboard Morphe patch bundle unlocking Pixel 11 Gemini Rambler + AI Writing Tools, supporting Pixel on-device Private AICore / Astrea.
2. **`GAYLE-rambler-Gboard-patches`** (`jasonwu1994/Gboard-patches`) — GboardWu Morphe patch suite for Gboard Rambler and global keyboard enhancements.
3. **`GAYLE-rambler-Gboard_Pro`** (`smartworldarafath/Gboard_Pro`) — Standalone-package PixelBoard-based Gboard fork (`com.gboardpro.app`) that installs side-by-side with stock Gboard.
4. **`GAYLE-rambler-enhancements`** (`abotmaker/gboard-rambler-enhancements`) — Power-user Rambler Morphe pack adding Hex waveforms, Spacebar trigger, Custom Instructions, MUSE_STATS Personal Dictionary, and Cursor-Aware Editing.
5. **`GAYLE-rambler-burble`** (`T0mSIlver/burble`) — Standalone Kotlin/Gradle Android APK providing Google Rambler dictation under *any* keyboard via a floating bubble.
6. **`GAYLE-rambler-custom-endpoint`** (`Zioyre/gboard-rambler-custom-endpoint`) — Morphe patch pack adding a toggleable custom self-hosted / local streaming endpoint (`stt_llm` / `voxtral` wire protocol) to Gboard Rambler.
7. **`GAYLE-rambler-humming-keyboard`** (`muhib-karim/humming-keyboard`) — 100% local/offline Apache-2.0 Android keyboard (FlorisBoard + NVIDIA Parakeet on `sherpa-onnx`) with Rambler-style filler removal and offline voice editing.

### Requested Feature Roadmap (Granular Feature Branches + Unit Tests)
After compiling and verifying the unmodified "granddaddy original" baseline build first, every enhancement will be developed on its own Git feature branch with unit tests:
- **`feat/rebrand-gayle`** — Lightweight personal branding layer (color palette, theme accents, app icon/label) without destabilizing core dictation.
- **`feat/transcript-clipboard`** — Running transcript clipboard: every transcription (cloud or local) is automatically captured into a persistent, searchable clipboard history.
- **`feat/storage-drive-keep`** — Configurable auto-save of transcripts to a chosen local phone folder, **Google Drive**, or **Google Keep**, with optional AI auto-categorization.
- **`feat/custom-local-endpoint`** — Endpoint selector supporting Pixel Private AICore/Astrea, cloud Rambler, or a fast local/self-hosted endpoint (e.g., Tiny Whisper, Parakeet, or local gateway).
- **`feat/custom-instructions-voice-first`** — Wispr Flow / Rambler-style custom instructions, per-app prompts, voice-first keyboard layout, and in-call / multitasking dictation.
- **`feat/hf-model-downloader`** — On-device model manager to download quantized weights directly from Hugging Face.
- **`feat/piper-tts-playback`** — Local text-to-speech playback (e.g., Piper or local ONNX TTS) for reading back transcripts or prompts, plus inter-app integration with other on-device audio/weight apps.
- **`feat/song-id-playback-capture`** — Dual-stream / internal audio capture ("name that song" button without pausing media playback) using Android's `AudioPlaybackCapture` API routed to music-recognition services.

---

## Part 2: Vesper's Engineering Philosophy for GAYLE-rambler

What Bunny is really building here is **not just a patched keyboard**—it is a **sovereign, voice-first personal capture layer** for the Pixel 11 Pro:
1. **Zero Lost Words:** Because Bunny talks constantly on the phone, dictation must never vanish into an ephemeral text box. Every spoken thought should land cleanly in a running clipboard and optionally sync to local storage, Google Drive, or Google Keep.
2. **Local Silicon First, Cloud Optional:** Leverage the Pixel 11 Pro's CPU, GPU, and Tensor TPU (Private AICore/Astrea, `sherpa-onnx`, Tiny Whisper / Parakeet, LiteRT) for low-latency, private dictation—with a clean switch to switch backends without changing muscle memory.
3. **Respect the Two-Track Reality (Bytecode Patch vs. Owned Source):**
   - **Track A (Morphe Patch Layer — PixelBoard + Enhancements + Custom Endpoint):** Patches Google's compiled Gboard APK via Smali/extension hooks. Best for native Gboard feel + Pixel AICore Rambler, but constrained by closed-source Gboard internals and ineligible for Google Play Store publication.
   - **Track B (Owned Kotlin/Gradle App — Burble / Humming Keyboard):** 100% open-source Android Kotlin code we fully control—ideal for heavy custom UI features (Drive/Keep sync, Hugging Face model downloads, Piper TTS, `AudioPlaybackCapture` Song ID) and eligible for private testing on Bunny's Google Play Console.
4. **Baseline First, Then Granular Branches:** Never mix 10 features into the first commit. First prove the unmodified upstream compiles green in GitHub Actions (applying our hard-won Android SDK CI lessons: native `$ANDROID_HOME` `sdkmanager`, JDK 21, Gradle 9.x), install and smoke-test the baseline on the Pixel 11 Pro, and only then branch one feature at a time with automated unit tests.
