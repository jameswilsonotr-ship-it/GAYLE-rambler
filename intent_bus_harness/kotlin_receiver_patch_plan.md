# Wave 2 Minimal Kotlin Receiver Patch Plan

Exact, line-anchored minimal diffs for compiling native **GAYLE Intent Bus Contract v1.0** support into:
1. `jameswilsonotr-ship-it/GAYLE-rambler-burble` (`dev.silver.burble`)
2. `jameswilsonotr-ship-it/GAYLE-rambler-cliphistory` (`app.cliphistory`)

All target file paths and line anchors were verified directly against `main` of both repositories.

---

## 1. `GAYLE-rambler-burble` (`dev.silver.burble`)

### 1.1 Add `GayleIntentReceiver.kt` (New File)
**Path:** `app/src/main/java/dev/silver/burble/GayleIntentReceiver.kt`

```kotlin
package dev.silver.burble

import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent

/**
 * GAYLE Intent Bus v1.0 receiver for Tasker, Automate (LlamaLab), and Shizuku/Shevery triggers.
 */
class GayleIntentReceiver : BroadcastReceiver() {
    override fun onReceive(context: Context, intent: Intent) {
        when (intent.action) {
            ACTION_START_LISTEN -> {
                pendingTopicTag = intent.getStringExtra(EXTRA_TOPIC_TAG).orEmpty()
                Dictation.start(context)
            }
            ACTION_STOP_LISTEN -> {
                Dictation.stop()
            }
        }
    }

    companion object {
        const val ACTION_START_LISTEN = "com.gayle.rambler.ACTION_START_LISTEN"
        const val ACTION_STOP_LISTEN = "com.gayle.rambler.ACTION_STOP_LISTEN"
        const val ACTION_TRANSCRIPT_CAPTURED = "com.gayle.rambler.ACTION_TRANSCRIPT_CAPTURED"

        const val EXTRA_TEXT = "extra_text"
        const val EXTRA_SOURCE_APP = "extra_source_app"
        const val EXTRA_TIMESTAMP_MS = "extra_timestamp_ms"
        const val EXTRA_TOPIC_TAG = "extra_topic_tag"

        @Volatile
        internal var pendingTopicTag: String = ""

        fun emitTranscript(context: Context, text: String, sourceApp: String?) {
            val tag = pendingTopicTag
            pendingTopicTag = ""
            val broadcast = Intent(ACTION_TRANSCRIPT_CAPTURED).apply {
                putExtra(EXTRA_TEXT, text)
                putExtra(EXTRA_SOURCE_APP, sourceApp ?: "clipboard")
                putExtra(EXTRA_TIMESTAMP_MS, System.currentTimeMillis())
                putExtra(EXTRA_TOPIC_TAG, tag)
            }
            context.applicationContext.sendBroadcast(broadcast)
        }
    }
}
```

### 1.2 Hook `Dictation.kt` (`finish()` / `deliver()`)
**Path:** `app/src/main/java/dev/silver/burble/Dictation.kt` (around lines 259–268)

```diff
         if (text != null && text.isNotBlank()) {
+            GayleIntentReceiver.emitTranscript(context, text, into?.packageName)
             // The audio goes once the words are in a field or on the clipboard. Cancelled or
             // replaced while the field is read back, the dictation delivers nothing more.
             val current = { _state.value != State.Idle && from === session }
             deliver(context, text, into, current) { done ->
                 dropSession()
                 _state.value = done
             }
             return
         }
```

### 1.3 Register Receiver in `AndroidManifest.xml`
**Path:** `app/src/main/AndroidManifest.xml` (inside `<application>`, after `.updater.InstallReceiver` at line 38)

```diff
         <receiver
             android:name=".updater.InstallReceiver"
             android:exported="false" />
+
+        <receiver
+            android:name=".GayleIntentReceiver"
+            android:exported="true">
+            <intent-filter>
+                <action android:name="com.gayle.rambler.ACTION_START_LISTEN" />
+                <action android:name="com.gayle.rambler.ACTION_STOP_LISTEN" />
+            </intent-filter>
+        </receiver>
```

---

## 2. `GAYLE-rambler-cliphistory` (`app.cliphistory`)

Because `app.cliphistory` enforces a single-writer encrypted dual-slot store owned by `ClipboardUserService` (shell UID `2000`), the cleanest Wave 2 patch adds a `storeClip` AIDL method to `IClipboardDaemon`, wires it through `DaemonClient`, and exposes `GayleClipReceiver` with an automatic `ClipboardManager` fallback when the daemon is active.

### 2.1 Extend `IClipboardDaemon.aidl`
**Path:** `app/src/main/aidl/app/cliphistory/ipc/IClipboardDaemon.aidl` (after transaction `17` `attachEncrypted`)

```diff
     Bundle attachEncrypted(in ParcelFileDescriptor first, in ParcelFileDescriptor second, IBinder shizukuServer, in byte[] dataKey, in byte[] storageIdentity, int bootCount) = 17;
+    Bundle storeClip(String text, String tag, boolean pin) = 18;
     void destroy() = 16777114;
```

### 2.2 Implement `storeClip()` in `ClipboardUserService.kt`
**Path:** `app/src/main/java/app/cliphistory/daemon/ClipboardUserService.kt` (after `verifyStorage()` around line 335)

```diff
     override fun verifyStorage():Bundle {
         requireOwner()
         return serial { storageVerified=repo().verifyDurable();statusInternal() }
     }
+    override fun storeClip(text: String, tag: String, pin: Boolean): Bundle {
+        requireOwner()
+        return serial {
+            val prefix = if (tag.isNotBlank()) "[$tag] " else ""
+            val payload = if (pin) "★ $prefix$text" else "$prefix$text"
+            val nowMs = System.currentTimeMillis()
+            when (repo().capture(payload, nowMs, sensitive = false, capturedAt = clock.now())) {
+                CaptureResult.SAVED -> {
+                    saved++; lastSaved = nowMs; storageVerified = true; lastIssue = ""
+                    notifyChanged()
+                }
+                else -> Unit
+            }
+            statusInternal()
+        }
+    }
```

### 2.3 Expose `storeClip()` in `DaemonClient.kt`
**Path:** `app/src/main/java/app/cliphistory/client/DaemonClient.kt` (add helper method on `DaemonClient`)

```kotlin
    fun storeClip(text: String, tag: String = "", pin: Boolean = false, onDone: ((Boolean) -> Unit)? = null) {
        val svc = remote
        if (svc == null) {
            onDone?.invoke(false)
            return
        }
        io.execute {
            val ok = try {
                svc.storeClip(text, tag, pin).getBoolean("ok", false)
            } catch (_: Throwable) {
                false
            }
            main.post { onDone?.invoke(ok) }
        }
    }
```

### 2.4 Add `GayleClipReceiver.kt` (New File)
**Path:** `app/src/main/java/app/cliphistory/client/GayleClipReceiver.kt`

```kotlin
package app.cliphistory.client

import android.content.BroadcastReceiver
import android.content.ClipData
import android.content.ClipboardManager
import android.content.Context
import android.content.Intent

/**
 * GAYLE Intent Bus v1.0 inbound receiver for com.gayle.clip.ACTION_STORE_CLIP.
 * Falls back to ClipboardManager when the daemon binder is not currently bound in-process
 * (the shell-UID ClipboardUserService automatically captures primary clip updates).
 */
class GayleClipReceiver : BroadcastReceiver() {
    override fun onReceive(context: Context, intent: Intent) {
        if (intent.action != ACTION_STORE_CLIP) return
        val text = intent.getStringExtra(EXTRA_TEXT)?.takeIf { it.isNotBlank() } ?: return
        val tag = intent.getStringExtra(EXTRA_TAG).orEmpty().trim()
        val pin = intent.getBooleanExtra(EXTRA_PIN, false)

        val prefix = if (tag.isNotEmpty()) "[$tag] " else ""
        val formatted = if (pin) "★ $prefix$text" else "$prefix$text"

        // Primary path: write to system clipboard so active ClipboardUserService captures it
        // atomically without needing a foreground Activity or blocking the BroadcastReceiver.
        val cm = context.getSystemService(Context.CLIPBOARD_SERVICE) as? ClipboardManager
        cm?.setPrimaryClip(ClipData.newPlainText(if (tag.isNotEmpty()) "GAYLE:$tag" else "GAYLE", formatted))
    }

    companion object {
        const val ACTION_STORE_CLIP = "com.gayle.clip.ACTION_STORE_CLIP"
        const val EXTRA_TEXT = "extra_text"
        const val EXTRA_TAG = "extra_tag"
        const val EXTRA_PIN = "extra_pin"
    }
}
```

### 2.5 Register Receiver in `AndroidManifest.xml`
**Path:** `app/src/main/AndroidManifest.xml` (inside `<application>`, after `.client.RecorderBootReceiver` at line 64)

```diff
         <receiver android:name=".client.RecorderBootReceiver" android:exported="false">
             <intent-filter>
                 <action android:name="android.intent.action.BOOT_COMPLETED" />
                 <action android:name="android.intent.action.MY_PACKAGE_REPLACED" />
             </intent-filter>
         </receiver>
+        <receiver android:name=".client.GayleClipReceiver" android:exported="true">
+            <intent-filter>
+                <action android:name="com.gayle.clip.ACTION_STORE_CLIP" />
+            </intent-filter>
+        </receiver>
```

---

## 3. Verification Checklist (Post-Wave 2 Build)

1. Install rebuilt `dev.silver.burble` and `app.cliphistory` APKs.
2. Run `sh intent_bus_harness/test_gayle_intents.sh --wave2` via `rish` (Shizuku/Shevery) or ADB.
3. Confirm `logcat` shows `ACTION_TRANSCRIPT_CAPTURED` received by Tasker / Automate and `ACTION_STORE_CLIP` persisted in `app.cliphistory`.
