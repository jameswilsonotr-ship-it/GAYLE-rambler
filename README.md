# GAYLE-rambler

> **Vesper and Bunny are programming this through Gemini Spark.**

Umbrella hub and local-synced Git workspace for forked Google **Rambler** voice-dictation mods, standalone Android Kotlin APKs, self-hosted streaming endpoint patches, and pure local/offline alternatives targeted for **Google Pixel 11 Pro**.

Read [`PHILOSOPHY.md`](./PHILOSOPHY.md) and [`ARCHITECTURE_WISPR_FLOW_PLUS.md`](./ARCHITECTURE_WISPR_FLOW_PLUS.md) (Wispr Flow research, front-end topic classifier, and 17-paragraph parallel ramble dispatcher) for the complete origin specification, feature roadmap, and two-track engineering philosophy.

## Forked Repositories (`repos/`)

| Submodule / Local Path | Forked Repo (`jameswilsonotr-ship-it`) | Upstream | Role |
|---|---|---|---|
| `repos/PixelBoard` | [GAYLE-rambler-PixelBoard](https://github.com/jameswilsonotr-ship-it/GAYLE-rambler-PixelBoard) | [Akshayykadam/PixelBoard](https://github.com/Akshayykadam/PixelBoard) | Canonical Gboard Morphe patcher (Cloud + Pixel Private AICore/Astrea) |
| `repos/Gboard-patches` | [GAYLE-rambler-Gboard-patches](https://github.com/jameswilsonotr-ship-it/GAYLE-rambler-Gboard-patches) | [jasonwu1994/Gboard-patches](https://github.com/jasonwu1994/Gboard-patches) | GboardWu Morphe patch suite for Gboard Rambler |
| `repos/Gboard_Pro` | [GAYLE-rambler-Gboard_Pro](https://github.com/jameswilsonotr-ship-it/GAYLE-rambler-Gboard_Pro) | [smartworldarafath/Gboard_Pro](https://github.com/smartworldarafath/Gboard_Pro) | Standalone-package Gboard mod (`com.gboardpro.app`) |
| `repos/gboard-rambler-enhancements` | [GAYLE-rambler-enhancements](https://github.com/jameswilsonotr-ship-it/GAYLE-rambler-enhancements) | [abotmaker/gboard-rambler-enhancements](https://github.com/abotmaker/gboard-rambler-enhancements) | Power-user Rambler Morphe pack (Custom Instructions, MUSE_STATS, cursor edits) |
| `repos/burble` | [GAYLE-rambler-burble](https://github.com/jameswilsonotr-ship-it/GAYLE-rambler-burble) | [T0mSIlver/burble](https://github.com/T0mSIlver/burble) | Standalone Kotlin/Gradle Android APK (floating-bubble Rambler under any keyboard) |
| `repos/gboard-rambler-custom-endpoint` | [GAYLE-rambler-custom-endpoint](https://github.com/jameswilsonotr-ship-it/GAYLE-rambler-custom-endpoint) | [Zioyre/gboard-rambler-custom-endpoint](https://github.com/Zioyre/gboard-rambler-custom-endpoint) | Toggleable custom self-hosted / local streaming endpoint patch for Gboard Rambler |
| `repos/offline-voice-input` | [GAYLE-rambler-offline-voice-input](https://github.com/jameswilsonotr-ship-it/GAYLE-rambler-offline-voice-input) | [notune/android_transcribe_app](https://github.com/notune/android_transcribe_app) | Pure on-device voice IME + RecognitionService working from any keyboard's mic |
| `repos/humming-keyboard` | [GAYLE-rambler-humming-keyboard](https://github.com/jameswilsonotr-ship-it/GAYLE-rambler-humming-keyboard) | [muhib-karim/humming-keyboard](https://github.com/muhib-karim/humming-keyboard) | 100% local/offline Apache-2.0 Android keyboard (FlorisBoard + NVIDIA Parakeet on `sherpa-onnx`) |

## Clone with All Submodules

```bash
git clone --recurse-submodules https://github.com/jameswilsonotr-ship-it/GAYLE-rambler.git
```

## Android APK CI/CD Lessons Learned (From `jameswilsonotr-ship-it` Runs)

- **Avoid `android-actions/setup-android@v3`**: Fails on GitHub runners with `Wrong version in preinstalled sdkmanager` (`HTTP 404`) and Node 20 deprecation errors (`chatter-gayle` runs `46711277233`/`46712668958`, `admiralty-tictactoe-openspec` run `48118983991`). Use the runner's preinstalled `$ANDROID_HOME/cmdline-tools/latest/bin/sdkmanager` directly (as verified in `chatter-gayle` commit `e0fbd8f` and `burble`'s `ci.yml`).
- **Match JDK 21 + Gradle 9.3.1 for AGP 9.x**: Fixed JDK 17 / Gradle mismatch failures in `Groxxporter` (`889d68b`) and `zenoh.apk` (`ee4213d`).
- **Node 24-Native Actions**: Prefer `actions/checkout@v5+` and `actions/setup-java@v5+` over `@v4`.
