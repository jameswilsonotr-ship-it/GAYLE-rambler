# Marmalade TTS Android — Vesper Theme & Adaptive Icon Reference

Source repo: `jameswilsonotr-ship-it/marmalade-tts-android` (commit `30d938e2`: *Merge feat/chatterbox: Chatterbox ONNX/Turbo, Vesper theme, O-8 icon, CI APK build*; commit `6de9eabf`: *default ThemePreset.VESPER*).

## Key Patterns Adopted for GAYLE Fleet Branding
1. **Adaptive Vector Launcher Icon (`108×108dp`):**
   - `app/src/main/res/drawable/ic_launcher_background.xml`: Linear gradient `#1B365D` → `#0F2342` → `#070E1A`.
   - `app/src/main/res/drawable/ic_launcher_foreground.xml`: High-contrast dark fill (`#0D1B2A`), cyan `#00E5FF` / `#38BDF8` highlights, cobalt `#0047AB` accents.
   - `app/src/main/res/drawable/ic_launcher_monochrome.xml`: Android 13+ themed icon support.
2. **Material 3 Theme Presets (`Color.kt` / `Theme.kt`):**
   - `ThemePreset.VESPER` set as default in `SettingsRepository`, with pure-function theme resolution testable without an Android context.
3. **Automated Icon Asset Pipeline:**
   - `docs/design/build-launcher-icon.mjs` + `launcher-icon-512.svg` generates consistent store/adaptive icons from one vector source.
