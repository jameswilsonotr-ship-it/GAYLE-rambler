# GAYLE-rambler — Wispr Flow Analysis & "Wispr Flow++" Architecture

**Co-Authored by Bunny & Vesper via Gemini Spark**

## 1. How Commercial Wispr Flow Actually Works on Android

Wispr Flow on Android (Android 13+) does **not** replace your keyboard. Instead, it uses four system primitives:
1. **Floating Flow Bubble (`SYSTEM_ALERT_WINDOW` / Display over other apps):** Appears automatically whenever a text field is focused, on top of *any* keyboard (Gboard, SwiftKey, FlorisBoard, etc.). Tap for hands-free dictation or press-and-hold.
2. **Android `AccessibilityService`:** Reads limited surrounding text context around the cursor (Context Awareness for proper nouns, app name, and tone/style) and injects the cleaned text directly into the focused input field.
3. **Unrestricted Battery + Ongoing Notification:** Prevents Android from killing the background bubble/accessibility service.
4. **Cloud AI Rewrite Pipeline:** Audio is streamed to Wispr's cloud servers, transcribed, rewritten (filler removal, self-correction repair, formatting, personal dictionary, spoken snippets, per-app tone), and pasted back. (Requires internet; Pro is $15/month; Android still trails Desktop on some per-app Styles/Snippets.)

**Why `GAYLE-rambler-burble` is our exact open-source starting point for this UX:** Burble uses the exact same floating-bubble-over-any-keyboard Android architecture, giving us full Kotlin/Gradle source control with zero root and zero subscription.

---

## 2. Bunny's "Wispr Flow++" Upgrade Architecture

Rather than stopping at single-shot dictation cleanup, GAYLE-rambler adds a **local-first intelligent capture and routing pipeline**:

1. **Front-End Small Model Topic Classifier (On-Device Pixel 11 Pro TPU/CPU):**
   - Runs a lightweight classifier over every completed transcript (e.g., `weather`, `truck-driving`, `ai-intelligence`, `olivia`, `dev-ops`, `personal`).
   - Automatically appends structured `#tags` and routes a copy of the transcript to a topic-specific storage bucket (local folder, Google Drive folder, or Google Keep note) while also keeping a running transcript clipboard.
2. **Long-Ramble Chunker & Parallel Inference Dispatcher:**
   - When Bunny dictates a long multi-topic stream (e.g., 17 paragraphs in a row), GAYLE-rambler does not dump a giant unindexed wall of text into a single prompt.
   - Instead, it segments the stream sentence-by-sentence / topic-by-topic, saves the full timestamped transcript to a cloud-accessible storage location (Google Drive / synced folder), and can either:
     - Pass a clean storage URI + structured index ("here is what Bunny said, sentence by sentence"), OR
     - Fan out segmented chunks as parallel API / local inference calls.
3. **Pluggable Local & Cloud Backends:**
   - **Pixel 11 Pro On-Device:** Private AICore / Astrea (via PixelBoard/Rambler), or local `sherpa-onnx` Parakeet / Tiny Whisper / Gemma-4 LiteRT.
   - **Self-Hosted Custom Endpoint:** Compatible with `gboard-rambler-custom-endpoint` (`/v1/rambler` wire protocol).
   - **Hugging Face Model Downloader + Piper TTS Playback + `AudioPlaybackCapture` Song ID:** Built cleanly as separate unit-tested feature branches.
4. **Build Environment Strategy:**
   - **Primary Now:** GitHub Actions CI/CD (JDK 21, native `$ANDROID_HOME` `sdkmanager`, exhaustive Gradle unit tests + lint + downloadable APK artifacts).
   - **Future Option:** Stage Android SDK / NDK / Gradle caches in **Smuggler's Cove** (`<=7.5 MB` Merkle-verified shards) for local sandbox builds when desired.
