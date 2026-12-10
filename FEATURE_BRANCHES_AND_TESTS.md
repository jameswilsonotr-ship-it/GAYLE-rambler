# GAYLE-rambler — Two-Fork Architecture, Feature Branches & Unit Test Matrix

**Co-Authored by Bunny & Vesper via Gemini Spark**  
**Baseline Verified:** `GAYLE-rambler-burble` (`v0.2.3-gayle-baseline`, APK `63.9 MB`, live-tested on Pixel 11 Pro with floating Burst bubble & clipboard capture!)

## 1. Why the Two-Fork + Intent Bus Strategy Works Best

Developing **GAYLE-Burble** (Voice Dictation & AI Routing) and **GAYLE-Clipboard** (Shizuku Background History + Cross-Platform E2EE Sync) as **two independent, unit-tested forks first**—connected by an explicit Android Intent contract—is cleaner and safer than building a monolith on day one:
- **Zero merge-conflict hell** while iterating fast on dictation UI vs. clipboard/sync storage.
- **Explicit Intent Handoff (`com.gayle.rambler.ACTION_TRANSCRIPT_CAPTURED`):** Every time GAYLE-Burble finishes a dictation, it copies to the system clipboard *and* broadcasts a structured Intent carrying `{text, timestamp_utc, source_package, topic_tags[], engine_mode, audio_uri}`.
- **Open Bus:** Both GAYLE-Clipboard *and* external apps (like `ShizuCallRecorder` or Termux scripts) can subscribe to or emit onto the exact same Intent bus. Once both APKs are rock-solid on your Pixel 11 Pro, we can optionally merge GAYLE-Clipboard's Room DB + sync module straight into GAYLE-Burble as a Gradle submodule (`:clipboard`).

## 2. Granular Feature Branches & Mandatory Unit Tests

### Track 1 — `GAYLE-rambler-burble` (Voice-First Floating Bubble App)

| Branch | Scope | Mandatory JUnit / Robolectric Unit Tests |
|---|---|---|
| `feat/01-rebrand-gayle` | GAYLE palette/theme accents, app label/icon, fix `versionName` (`0.2.3-gayle`), point in-app updater from `T0mSIlver/burble` to `jameswilsonotr-ship-it/GAYLE-rambler-burble` | `UpdaterUrlTest` (verifies release URL points to `jameswilsonotr-ship-it`), `ThemeTokenTest` |
| `feat/02-intent-bus-clipboard` | Always copy completed transcript to running buffer + emit `ACTION_TRANSCRIPT_CAPTURED` Intent with metadata (`source_app`, `timestamp`, `engine`) | `TranscriptIntentBuilderTest` (Robolectric Intent extras verification), `ClipboardDedupeTest` |
| `feat/03-topic-classifier-tags` | Lightweight on-device front-end topic classifier (`#weather`, `#truck-driving`, `#ai`, `#olivia`, custom user rules) + 17-paragraph sentence/topic chunker | `TopicClassifierTest` (deterministic tag assignment across 20 sample transcripts), `LongRambleChunkerTest` (splits 17-paragraph input without losing words) |
| `feat/04-drive-keep-storage` | Settings picker for local SAF folder + Google Drive / Google Keep export + cloud-URI handoff for parallel AI inference | `TranscriptMarkdownSerializerTest`, `FolderRoutingRuleTest`, `UriHandoffPayloadTest` |
| `feat/05-custom-local-endpoint` | Backend selector: Pixel AICore/Rambler vs. self-hosted `/v1/rambler` gateway (from `gboard-rambler-custom-endpoint`) vs. on-device Tiny Whisper / Parakeet | `EndpointHealthParserTest`, `BackendFallbackTest` (offline fallback when cloud unreachable) |
| `feat/06-aicore-mlkit-speech` | Native Pixel 11 Pro acceleration via Google **ML Kit GenAI Speech Recognition & TTS + AICore** (from `google-ai-edge/gallery`) | `MlKitSpeechAdapterTest` (mocked availability check + graceful fallback) |
| `feat/07-hf-models-piper-tts` | Hugging Face GGUF/ONNX model downloader + local Piper/GenAI TTS playback of transcripts | `ModelChecksumVerifierTest`, `SentenceTtsSchedulerTest` |
| `feat/08-dual-stream-song-id` | Dual-stream internal audio capture (`AudioPlaybackCapture` + Shizuku `cally` patterns) for 1-tap "Name That Song" without pausing playback | `AudioCaptureConfigTest`, `SongIdRequestBuilderTest` |

### Track 2 — `GAYLE-rambler-cliphistory` + `GAYLE-rambler-ClipCascade` (Clipboard & Sync)

| Branch | Scope | Mandatory Unit Tests |
|---|---|---|
| `feat/clip-01-baseline-ci` | Native `$ANDROID_HOME` `sdkmanager` + JDK 21 GitHub Actions CI + permanent GitHub Releases `.apk` | Gradle `assembleDebug`, `testDebugUnitTest`, `lintRelease` |
| `feat/clip-02-gayle-intent-receiver` | Receive `ACTION_TRANSCRIPT_CAPTURED` directly from GAYLE-Burble, store `#tags` + `source_app` in Room/SQLite alongside Shizuku background clips | `GayleIntentReceiverTest`, `TaggedClipDaoTest` |
| `feat/clip-03-local-and-cloud-sync` | Local-only SQLite + `.zip` SAF backup AND optional E2EE P2P / self-hosted cloud sync (ClipCascade / Drive) | `ClipEncryptionRoundTripTest`, `SyncConflictResolverTest` |
