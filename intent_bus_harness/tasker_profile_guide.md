# Tasker Profile & Action Field Guide — GAYLE Intent Bus v1.0

Exact Tasker field values (`Action`, `Cat`, `Extra`, `Package`, `Class`, `Target`) for wiring **Burble (`dev.silver.burble`)**, **ClipHistory (`app.cliphistory`)**, and **ShizukuRunner (`com.shizuku.uninstaller`)** into Tasker.

> **49 CFR 395.22 Compliance:** Never bind Tasker profiles to write, tap, or inject text into ELD, Hours of Service, or J1939 screens. Any `Go.Driver` workflow profile must remain strictly read-only (`My Loads` / `Workflow` screens only).

---

## 1. Profile: Receive Burble Transcript (`Intent Received`)

**Event:** `System -> Intent Received`

| Tasker Field | Value |
|---|---|
| **Action** | `com.gayle.rambler.ACTION_TRANSCRIPT_CAPTURED` |
| **Cat** | `None` |
| **Mime Type** | *(leave blank)* |
| **Scheme** | *(leave blank)* |
| **Priority** | `Normal` |

### Variables Automatically Populated by Tasker
Tasker exposes every intent extra as a lowercase local variable:
- `%extra_text` — Dictated transcript string
- `%extra_source_app` — Originating app package name (e.g., `com.google.android.keep`)
- `%extra_timestamp_ms` — Epoch milliseconds
- `%extra_topic_tag` — Topic tag (may be empty if not pre-tagged)

### Recommended Entry Task (`GAYLE_Route_Transcript`)
1. **If** `%extra_topic_tag` `!Set` -> run Regex classification into `%gayle_tag` (`LOAD`, `FUEL`, `MAINT`, `FLEET`, `NOTE`) and `%gayle_pin` (`true`/`false`).
2. **Action (Wave 2 Native):** `Send Intent` -> `com.gayle.clip.ACTION_STORE_CLIP` (Section 2).
3. **Action (Today Fallback):** `Set Clipboard` -> Text: `[%gayle_tag] %extra_text` (automatically captured by `app.cliphistory` Shizuku/Shevery daemon).
4. **Action (Optional Local Log):** `Write File` -> File: `Documents/GAYLE/transcripts_log.txt`, Text: `%DATE %TIME [%gayle_tag] (%extra_source_app): %extra_text`, Append: `On`, Add Newline: `On`.

---

## 2. Task Action: Store Clip in ClipHistory (`Send Intent` — Wave 2)

**Action:** `System -> Send Intent`

| Tasker Field | Value |
|---|---|
| **Action** | `com.gayle.clip.ACTION_STORE_CLIP` |
| **Cat** | `None` |
| **Mime Type** | *(leave blank)* |
| **Data** | *(leave blank)* |
| **Extra (1)** | `extra_text:%extra_text` |
| **Extra (2)** | `extra_tag:%gayle_tag` |
| **Extra (3)** | `extra_pin:%gayle_pin` *(use `true` or `false`)* |
| **Package** | `app.cliphistory` |
| **Class** | `app.cliphistory.client.GayleClipReceiver` |
| **Target** | `Broadcast Receiver` |

*(Note: For ClipHistory validation builds, change Package to `app.cliphistory.validation`.)*

---

## 3. Task Action: Start Burble Listening (`Send Intent`)

### Option A — Wave 2 Native (Release & Debug Builds)
**Action:** `System -> Send Intent`

| Tasker Field | Value |
|---|---|
| **Action** | `com.gayle.rambler.ACTION_START_LISTEN` |
| **Cat** | `None` |
| **Extra (1)** | `extra_topic_tag:LOAD` *(optional)* |
| **Package** | `dev.silver.burble` |
| **Class** | `dev.silver.burble.GayleIntentReceiver` |
| **Target** | `Broadcast Receiver` |

### Option B — Works TODAY on Debug Builds via ShizukuRunner (`com.shizuku.uninstaller/.Exec`)
Because `dev.silver.burble/.DebugReceiver` requires `android.permission.DUMP` (held by Shizuku/Shevery shell UID `2000`), invoke it through `GAYLE-rambler-ShizukuRunner`:

**Action:** `System -> Send Intent`

| Tasker Field | Value |
|---|---|
| **Action** | *(leave blank)* |
| **Cat** | `None` |
| **Extra (1)** | `content:am broadcast -n dev.silver.burble/.DebugReceiver --es do start` |
| **Package** | `com.shizuku.uninstaller` |
| **Class** | `com.shizuku.uninstaller.Exec` |
| **Target** | `Activity` |

---

## 4. Task Action: Stop Burble Listening (`Send Intent`)

### Option A — Wave 2 Native
**Action:** `System -> Send Intent`

| Tasker Field | Value |
|---|---|
| **Action** | `com.gayle.rambler.ACTION_STOP_LISTEN` |
| **Cat** | `None` |
| **Package** | `dev.silver.burble` |
| **Class** | `dev.silver.burble.GayleIntentReceiver` |
| **Target** | `Broadcast Receiver` |

### Option B — Works TODAY on Debug Builds via ShizukuRunner
**Action:** `System -> Send Intent`

| Tasker Field | Value |
|---|---|
| **Action** | *(leave blank)* |
| **Cat** | `None` |
| **Extra (1)** | `content:am broadcast -n dev.silver.burble/.DebugReceiver --es do stop` |
| **Package** | `com.shizuku.uninstaller` |
| **Class** | `com.shizuku.uninstaller.Exec` |
| **Target** | `Activity` |

---

## 5. Task Action: Synthetic Transcript Smoke Test (Today via ShizukuRunner)

Use this to test your Tasker/Automate downstream pipeline without speaking into the microphone:

**Action:** `System -> Send Intent`

| Tasker Field | Value |
|---|---|
| **Action** | *(leave blank)* |
| **Cat** | `None` |
| **Extra (1)** | `content:am broadcast -a com.gayle.rambler.ACTION_TRANSCRIPT_CAPTURED --es extra_text "Fuel stop 118 gallons Pilot Owensboro" --es extra_source_app "tasker.test" --el extra_timestamp_ms 1796936000000 --es extra_topic_tag ""` |
| **Package** | `com.shizuku.uninstaller` |
| **Class** | `com.shizuku.uninstaller.Exec` |
| **Target** | `Activity` |
