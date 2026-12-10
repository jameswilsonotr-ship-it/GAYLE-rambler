# GAYLE-rambler

Umbrella hub for forked Google **Rambler** voice-dictation mods, standalone Android apps, self-hosted endpoint patches, and pure local/offline alternatives targeted for **Google Pixel 11 Pro** APK builds.

## Forked Repositories (`repos/`)

| Submodule / Fork | Upstream | Role |
|---|---|---|
| [`repos/PixelBoard`](https://github.com/jameswilsonotr-ship-it/GAYLE-rambler-PixelBoard) | [Akshayykadam/PixelBoard](https://github.com/Akshayykadam/PixelBoard) | Canonical Gboard Morphe patcher unlocking Pixel 11 Gemini Rambler + AI Writing Tools (Cloud + Pixel Private AICore/Astrea) |
| [`repos/Gboard-patches`](https://github.com/jameswilsonotr-ship-it/GAYLE-rambler-Gboard-patches) | [jasonwu1994/Gboard-patches](https://github.com/jasonwu1994/Gboard-patches) | GboardWu Morphe patch suite for Gboard Rambler & global enhancements |
| [`repos/Gboard_Pro`](https://github.com/jameswilsonotr-ship-it/GAYLE-rambler-Gboard_Pro) | [smartworldarafath/Gboard_Pro](https://github.com/smartworldarafath/Gboard_Pro) | Standalone-package Gboard mod (com.gboardpro.app) based on PixelBoard architecture |
| [`repos/gboard-rambler-enhancements`](https://github.com/jameswilsonotr-ship-it/GAYLE-rambler-enhancements) | [abotmaker/gboard-rambler-enhancements](https://github.com/abotmaker/gboard-rambler-enhancements) | Power-user Rambler Morphe pack (Hex waveforms, Spacebar trigger, Custom Instructions, MUSE_STATS Personal Dictionary, Cursor-Aware Editing) |
| [`repos/burble`](https://github.com/jameswilsonotr-ship-it/GAYLE-rambler-burble) | [T0mSIlver/burble](https://github.com/T0mSIlver/burble) | Standalone Kotlin Android APK bringing Google Rambler dictation to any keyboard via a floating bubble |
| [`repos/gboard-rambler-custom-endpoint`](https://github.com/jameswilsonotr-ship-it/GAYLE-rambler-custom-endpoint) | [Zioyre/gboard-rambler-custom-endpoint](https://github.com/Zioyre/gboard-rambler-custom-endpoint) | Morphe patch pack adding a toggleable custom self-hosted / local streaming endpoint to Gboard Rambler |
| [`repos/humming-keyboard`](https://github.com/jameswilsonotr-ship-it/GAYLE-rambler-humming-keyboard) | [muhib-karim/humming-keyboard](https://github.com/muhib-karim/humming-keyboard) | 100% local/offline Apache-2.0 Android keyboard (FlorisBoard + NVIDIA Parakeet on sherpa-onnx) with Rambler-style filler removal & offline voice editing |

## Clone with All Submodules

```bash
git clone --recurse-submodules https://github.com/jameswilsonotr-ship-it/GAYLE-rambler.git
```

## Android APK CI/CD Lessons Learned (from `jameswilsonotr-ship-it` Runs)

- **Avoid `android-actions/setup-android@v3`**: Fails on GitHub runners with `Wrong version in preinstalled sdkmanager` (`HTTP 404`) and Node 20 deprecation errors (`chatter-gayle` runs `46711277233`/`46712668958`, `admiralty-tictactoe-openspec` run `48118983991`). Use the runner's preinstalled `$ANDROID_HOME/cmdline-tools/latest/bin/sdkmanager` directly.
- **Match JDK 21 + Gradle 9.3.1 for AGP 9.x**: Fixed JDK 17 / Gradle mismatch failures in `Groxxporter` (`889d68b`) and `zenoh.apk` (`ee4213d`).
- **Upgrade GitHub Actions to Node 24-native versions**: Prefer `actions/checkout@v5` and `actions/setup-java@v5` over `@v4`.
