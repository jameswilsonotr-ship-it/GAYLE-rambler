# GAYLE Intent Bus & Test Harness (`intent_bus_harness/`)

**Contract Version:** `GAYLE Intent Bus Contract v1.0`  
**Target Stack:** `GAYLE-rambler-burble`, `GAYLE-rambler-cliphistory`, `GAYLE-rambler-mobilerun-portal`, `GAYLE-rambler-humming-keyboard`, `GAYLE-rambler-ShizukuRunner`, plus **Tasker**, **Automate (LlamaLab)**, and **Shevery / Shizuku** (shell UID `2000`).

> **49 CFR 395.22 Compliance (Strict Read-Only Boundary):** Any automation, accessibility read (`com.mobilerun.portal`), or voice-note capture touching **RTI Workflow (`Go.Driver`)** is **strictly read-only** (`My Loads` and `Workflow` screens only). **ZERO** writes, taps, keystrokes, or intents may ever target ELD, Hours of Service (HOS), or J1939/CAN interfaces.

---

## 1. Architecture Overview

```
                    +-------------------------------------+
                    |  Tasker / Automate (LlamaLab)       |
                    |  - Highway voice triggers           |
                    |  - Regex topic tagging              |
                    |  - ClipHistory / Drive / Keep sync  |
                    +---------+---------------+-----------+
                              |               ^
        ACTION_START_LISTEN   |               |  ACTION_TRANSCRIPT_CAPTURED
        ACTION_STOP_LISTEN    |               |  (extra_text, extra_source_app,
                              v               |   extra_timestamp_ms, extra_topic_tag)
                    +---------+---------------+-----------+
                    |  GAYLE-rambler-burble               |
                    |  pkg: dev.silver.burble             |
                    |  - Dictation / MicService           |
                    |  - InsertionService (A11y)          |
                    |  - DebugReceiver (WORKS TODAY)      |
                    +-----------------+-------------------+
                                      |
               TODAY: ClipboardManager / cmd clipboard set
               WAVE 2: com.gayle.clip.ACTION_STORE_CLIP
                                      v
                    +-----------------+-------------------+
                    |  GAYLE-rambler-cliphistory          |
                    |  pkg: app.cliphistory               |
                    |  - ClipboardUserService (UID 2000)  |
                    |  - Shevery / Shizuku encrypted store|
                    +-------------------------------------+
                                      ^
                                      |  Shevery / Shizuku / ADB shell
                    +-----------------+-------------------+
                    |  Bridge & Companion Surfaces        |
                    |  - com.mobilerun.portal (Provider)  |
                    |  - com.humming.keyboard (IME)       |
                    |  - com.shizuku.uninstaller (.Exec)  |
                    +-------------------------------------+
```

---

## 2. Verified Android Package & Component Map

Every package name, component, permission, and intent filter below was verified directly from each repository's `AndroidManifest.xml`, `build.gradle(.kts)`, and Kotlin/Java sources (zero invented component names).

### 2.1 `GAYLE-rambler-burble`
- **Repository:** `jameswilsonotr-ship-it/GAYLE-rambler-burble`
- **Application ID / Namespace:** `dev.silver.burble` (`minSdk=33`, `targetSdk=36`)
- **Key Permissions:** `RECORD_AUDIO`, `INTERNET`, `VIBRATE`, `ACCESS_NETWORK_STATE`, `POST_NOTIFICATIONS`, `FOREGROUND_SERVICE`, `FOREGROUND_SERVICE_MICROPHONE`, `REQUEST_INSTALL_PACKAGES`, `REQUEST_IGNORE_BATTERY_OPTIMIZATIONS`

| Component | Type | Exported | Permission | Intent Filters / Notes |
|---|---|---|---|---|
| `dev.silver.burble/.MainActivity` | Activity | `true` | None | `android.intent.action.MAIN` / `LAUNCHER` |
| `dev.silver.burble/.DictationTile` | Service (QS Tile) | `true` | `BIND_QUICK_SETTINGS_TILE` | `android.service.quicksettings.action.QS_TILE` (`TOGGLEABLE_TILE=true`) |
| `dev.silver.burble/.HandoffProvider` | ContentProvider | `true` | None (`enabled=@bool/handoff`) | Authority `dev.silver.burble.handoff`; `ContentResolver.call` methods `hello`, `start`, `state` (default IME or debug shell) |
| `dev.silver.burble/.MicService` | Service (FGS mic) | `false` | None | Internal actions: `dev.silver.burble.mic.STOP`, `dev.silver.burble.mic.CANCEL` |
| `dev.silver.burble/.InsertionService` | AccessibilityService | `false` | `BIND_ACCESSIBILITY_SERVICE` | `android.accessibilityservice.AccessibilityService` |
| `dev.silver.burble/.updater.InstallReceiver` | BroadcastReceiver | `false` | None | Internal package-installer callback |
| `dev.silver.burble/.DebugReceiver` *(debug build only)* | BroadcastReceiver | `true` | `android.permission.DUMP` | **Works today via ADB/Shizuku/Shevery UID 2000:** `--es do start\|stop\|retry\|fake\|clip`, `--es text '...'`, `--es answer '...'`, `--es insert rewrite\|type` |
| `dev.silver.burble/.DebugFieldsActivity` *(debug only)* | Activity | `true` | None | Debug text-field harness |
| `dev.silver.burble/.DebugAutoFocusActivity` *(debug only)* | Activity | `true` | None | Debug auto-focus harness |

### 2.2 `GAYLE-rambler-cliphistory`
- **Repository:** `jameswilsonotr-ship-it/GAYLE-rambler-cliphistory`
- **Application ID / Namespace:** `app.cliphistory` (validation suffix `.validation`; `minSdk=30`, `targetSdk=37`)
- **Key Permissions:** `moe.shizuku.manager.permission.API_V23`, `com.hamondev.shevery.permission.PRIVILEGED_API`, `FOREGROUND_SERVICE`, `FOREGROUND_SERVICE_SPECIAL_USE`, `POST_NOTIFICATIONS`, `RECEIVE_BOOT_COMPLETED`
- **Queried Service Packages:** `moe.shizuku.privileged.api`, `com.churan.shizako`, `eu.darken.porter`, `com.hamondev.shevery`, `af.shizuku.plus.api`

| Component | Type | Exported | Permission | Intent Filters / Notes |
|---|---|---|---|---|
| `app.cliphistory/.ui.MainActivity` | Activity | `true` | None | `android.intent.action.MAIN` / `LAUNCHER` |
| `app.cliphistory/.ui.ClipboardTileService` | Service (QS Tile) | `true` | `BIND_QUICK_SETTINGS_TILE` | `android.service.quicksettings.action.QS_TILE` |
| `rikka.shizuku.ShizukuProvider` | ContentProvider | `true` | `INTERACT_ACROSS_USERS_FULL` | Authority `${applicationId}.shizuku` |
| `app.cliphistory/.client.RecordingRecoveryService` | Service (FGS specialUse) | `false` | None | Reconnects authorized Shizuku/Shevery helper |
| `app.cliphistory/.client.RecorderBootReceiver` | BroadcastReceiver | `false` | None | `BOOT_COMPLETED`, `MY_PACKAGE_REPLACED` |
| `app.cliphistory.daemon.ClipboardUserService` | Shizuku UserService (AIDL) | N/A (shell UID 2000) | Owner UID check | Implements `app.cliphistory.ipc.IClipboardDaemon`; monitors system clipboard via `PlatformClipboardBridge` into encrypted dual-slot `HistoryRepository` |

### 2.3 `GAYLE-rambler-mobilerun-portal`
- **Repository:** `jameswilsonotr-ship-it/GAYLE-rambler-mobilerun-portal`
- **Application ID / Namespace:** `com.mobilerun.portal` (`minSdk=26`, `targetSdk=34`)

| Component | Type | Exported | Permission | Intent Filters / Notes |
|---|---|---|---|---|
| `com.mobilerun.portal/.ui.MainActivity` | Activity | `true` | None | `android.intent.action.MAIN` / `LAUNCHER` |
| `com.mobilerun.portal/.service.MobilerunContentProvider` | ContentProvider | `true` | None | Authority `com.mobilerun.portal`; URIs include `ping`, `state`, `a11y_tree`, `clipboard/get`, `clipboard/set`, `keyboard/*`, `triggers/*`, `cloud/tasks/launch` (**read-only** on `Go.Driver`!) |
| `com.mobilerun.portal/.input.MobilerunKeyboardIME` | InputMethodService | `true` | `BIND_INPUT_METHOD` | `android.view.InputMethod` |
| `com.mobilerun.portal/.service.MobilerunNotificationListener` | NotificationListenerService | `true` | `BIND_NOTIFICATION_LISTENER_SERVICE` | `android.service.notification.NotificationListenerService` |
| `com.mobilerun.portal/.service.MobilerunAccessibilityService` | AccessibilityService | `false` | `BIND_ACCESSIBILITY_SERVICE` | `android.accessibilityservice.AccessibilityService` |
| `com.mobilerun.portal/.update.UpdateRelaunchReceiver` | BroadcastReceiver | `true` | None | `MY_PACKAGE_REPLACED` |
| `com.mobilerun.portal/.service.ReverseConnectionRestartReceiver` | BroadcastReceiver | `true` | None | `BOOT_COMPLETED`, `MY_PACKAGE_REPLACED` |
| `com.mobilerun.portal/.triggers.TriggerBootReceiver` | BroadcastReceiver | `true` | None | `BOOT_COMPLETED`, `LOCKED_BOOT_COMPLETED` |
| `com.mobilerun.portal/.triggers.TriggerSmsReceiver` | BroadcastReceiver | `true` | `BROADCAST_SMS` | `android.provider.Telephony.SMS_RECEIVED` |
| Non-exported internal components | Services/Activities/Receivers | `false` | None | `.service.PortalService`, `.service.ReverseConnectionService`, `.service.LocalServerForegroundService`, `.service.ScreenCaptureService`, `.keepalive.KeepAliveService`, `.ui.ScreenCaptureActivity`, `.ui.settings.SettingsActivity`, `.ui.triggers.TriggerRulesActivity`, `.ui.triggers.TriggerRuleEditorActivity`, `.ui.taskprompt.TaskHistoryActivity`, `.ui.taskprompt.TaskDetailsActivity`, `.triggers.TriggerAlarmReceiver`, `.sms.SmsSendResultReceiver`, `.service.LocalWsNotificationActionReceiver`, `.taskprompt.TaskPromptNotificationActionReceiver`, `.update.UpdateInstallReceiver` |

### 2.4 `GAYLE-rambler-humming-keyboard`
- **Repository:** `jameswilsonotr-ship-it/GAYLE-rambler-humming-keyboard`
- **Application ID:** `com.humming.keyboard` (debug suffix `.debug`) | **Namespace:** `dev.patrickgold.florisboard`

| Component | Type | Exported | Permission | Intent Filters / Notes |
|---|---|---|---|---|
| `dev.patrickgold.florisboard.SettingsLauncherAlias` | Activity Alias | `true` | None | `android.intent.action.MAIN` / `LAUNCHER` |
| `dev.patrickgold.florisboard.app.FlorisAppActivity` | Activity | `true` | None | `VIEW` (`ui://florisboard/`), `VIEW`/`SEND` (`application/vnd.florisboard.extension+zip`) |
| `dev.patrickgold.florisboard.ime.clipboard.FlorisCopyToClipboardActivity` | Activity | `true` | None | `android.intent.action.SEND` (`image/*`, `content://` URIs only) |
| `dev.patrickgold.florisboard.FlorisImeService` | InputMethodService | `true` | `BIND_INPUT_METHOD` | `android.view.InputMethod` |
| `dev.patrickgold.florisboard.FlorisSpellCheckerService` | SpellCheckerService | `true` | `BIND_TEXT_SERVICE` | `android.service.textservice.SpellCheckerService` |
| `com.humming.keyboard.DictationService` | Service (FGS mic) | `false` | None | Internal action: `com.humming.keyboard.action.STOP_DICTATION` |
| `com.humming.keyboard.PermissionActivity` | Activity | `false` | None | Runtime mic permission prompt |
| `com.humming.keyboard.UpdateInstallReceiver` | BroadcastReceiver | `false` | None | Internal package-installer callback |

### 2.5 `GAYLE-rambler-ShizukuRunner`
- **Repository:** `jameswilsonotr-ship-it/GAYLE-rambler-ShizukuRunner`
- **Application ID / Package:** `com.shizuku.uninstaller` (`minSdk=23`, `targetSdk=32`)

| Component | Type | Exported | Permission | Intent Filters / Notes |
|---|---|---|---|---|
| `com.shizuku.uninstaller/.MainActivity` | Activity | `true` | None | `android.intent.action.MAIN` / `LAUNCHER` |
| `com.shizuku.uninstaller/.Exec` | Activity | `true` | None | **Works today:** reads `String` extra `"content"` and executes it via `Shizuku.newProcess(new String[]{"sh"}, null, null)` |
| `rikka.shizuku.ShizukuProvider` | ContentProvider | `true` | `INTERACT_ACROSS_USERS_FULL` | Authority `com.shizuku.uninstaller.shizuku` |

---

## 3. GAYLE Intent Bus Contract v1.0

### 3.1 Outbound Broadcast — Burble Transcript Captured
- **Action:** `com.gayle.rambler.ACTION_TRANSCRIPT_CAPTURED`
- **Sender:** `dev.silver.burble` (`Dictation.deliver()`)
- **Extras:**
  - `extra_text` (`String`, required): Final non-blank dictated transcript.
  - `extra_source_app` (`String`, optional): Package name of the target app being dictated into (e.g., `com.google.android.keep`), or `"clipboard"` when no field took focus.
  - `extra_timestamp_ms` (`Long`, required): Epoch milliseconds (`System.currentTimeMillis()`).
  - `extra_topic_tag` (`String`, optional): Pre-classified topic tag if detected (e.g., `LOAD`, `FUEL`, `NOTE`, `FLEET`, or `""` for downstream Tasker/Automate regex tagging).

### 3.2 Inbound Receiver — ClipHistory Store Clip
- **Action:** `com.gayle.clip.ACTION_STORE_CLIP`
- **Target Package:** `app.cliphistory` (`app.cliphistory/.client.GayleClipReceiver` in Wave 2)
- **Extras:**
  - `extra_text` (`String`, required): Text payload to store in ClipHistory.
  - `extra_tag` (`String`, optional): Topic/category prefix or metadata tag (e.g., `[FLEET]`).
  - `extra_pin` (`Boolean`, optional, default `false`): Marks clip for priority retention / pinning.

### 3.3 Inbound Control — Tasker / Automate -> Burble Listen Control
- **Start Action:** `com.gayle.rambler.ACTION_START_LISTEN`
- **Stop Action:** `com.gayle.rambler.ACTION_STOP_LISTEN`
- **Target Package:** `dev.silver.burble` (`dev.silver.burble/.GayleIntentReceiver` in Wave 2)
- **Optional Extras (Start):**
  - `extra_topic_tag` (`String`, optional): Topic tag to attach to the resulting `ACTION_TRANSCRIPT_CAPTURED` broadcast.

---

## 4. Glue Commands That Work TODAY (Before Wave 2 Recompilation)

Run these via **Shevery**, **Shizuku (`rish`)**, **ADB shell**, or **`com.shizuku.uninstaller/.Exec`** (shell UID `2000`):

### 4.1 Drive Burble Debug Builds Today (`dev.silver.burble/.DebugReceiver`)
```sh
# Start listening
am broadcast -n dev.silver.burble/.DebugReceiver --es do start

# Stop listening and finalize transcript
am broadcast -n dev.silver.burble/.DebugReceiver --es do stop

# Inject a synthetic transcript end-to-end (no mic required)
am broadcast -n dev.silver.burble/.DebugReceiver --es text "GAYLE smoke test: fuel receipt 142.50"
```

### 4.2 Push Text into ClipHistory Today (Automatic Clipboard Capture)
Because `app.cliphistory` runs `ClipboardUserService` as shell UID `2000` watching the system clipboard via `PlatformClipboardBridge`, setting the system clipboard persists directly into ClipHistory's encrypted store:
```sh
# Android 13+ shell clipboard write (captured automatically by ClipHistory)
cmd clipboard set "GAYLE_TAG:LOAD | Check Go.Driver My Loads screen (read-only)"

# Verify via Mobilerun Portal ContentProvider (if installed)
content query --uri content://com.mobilerun.portal/clipboard/get
content insert --uri content://com.mobilerun.portal/clipboard/set --bind text:s:"GAYLE portal clipboard handoff"
```

### 4.3 Run Any Shizuku Shell Command from Tasker / Automate Today (`ShizukuRunner`)
```sh
am start -n com.shizuku.uninstaller/.Exec --es content "am broadcast -n dev.silver.burble/.DebugReceiver --es do start"
```

---

## 5. Files in This Harness

| File | Purpose |
|---|---|
| `README.md` | Full architecture, verified manifest component map, Intent Bus Contract v1.0, and zero-compile glue commands. |
| `test_gayle_intents.sh` | Runnable Termux / ADB / Shizuku (`rish`) test harness that probes installed packages, verifies exported components, exercises `am broadcast` / `am start`, and tests clipboard handoff. |
| `automate_flow_spec.json` | Structured Automate (LlamaLab) flow blueprint: Broadcast Receive -> Regex Topic Tagger -> ClipHistory Store / Drive Sync. |
| `tasker_profile_guide.md` | Exact Tasker `Send Intent` and `Intent Received` field values (`Action`, `Cat`, `Extra`, `Package`, `Class`, `Target`) for both Today and Wave 2. |
| `kotlin_receiver_patch_plan.md` | Minimal, line-anchored Kotlin + `AndroidManifest.xml` diffs for `GAYLE-rambler-burble` and `GAYLE-rambler-cliphistory` (Wave 2 compilation). |

---

## 6. Quick Setup Walkthrough

1. **Verify Installed Packages & Shizuku/Shevery Access:**
   ```sh
   sh intent_bus_harness/test_gayle_intents.sh
   ```
2. **Wire Tasker:** Follow `tasker_profile_guide.md` to create the `GAYLE Start Listen`, `GAYLE Stop Listen`, `GAYLE Transcript Router`, and `GAYLE Store Clip` profiles/tasks.
3. **Wire Automate (LlamaLab):** Build the flow blocks specified in `automate_flow_spec.json` (7 blocks: Broadcast Receive -> Regex Tag -> ClipHistory Broadcast + Clipboard Fallback -> Optional Drive/Keep log).
4. **Wave 2 Native Compilation:** Apply the exact diffs in `kotlin_receiver_patch_plan.md` to `GAYLE-rambler-burble` and `GAYLE-rambler-cliphistory` so release builds emit `ACTION_TRANSCRIPT_CAPTURED` and accept `ACTION_START_LISTEN` / `ACTION_STOP_LISTEN` / `ACTION_STORE_CLIP` without needing debug builds or clipboard workarounds.
