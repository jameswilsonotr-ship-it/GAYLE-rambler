#!/system/bin/sh
# ==============================================================================
# GAYLE Intent Bus & Clipboard Handoff Test Harness (v1.0)
# Compatible with: Termux (via rish/Shizuku/Shevery), ADB shell, or local sh
#
# STRICT 49 CFR 395.22 COMPLIANCE:
#   This harness NEVER touches ELD, HOS, or J1939 interfaces. Any Go.Driver
#   inspection via com.mobilerun.portal is strictly READ-ONLY.
#
# Usage:
#   sh test_gayle_intents.sh                 # Full probe + safe dry-run tests
#   sh test_gayle_intents.sh --live-dictate  # Also fire Burble DebugReceiver start/stop
#   sh test_gayle_intents.sh --wave2         # Also test Wave 2 native GAYLE intents
# ==============================================================================

set -u

LIVE_DICTATE=0
TEST_WAVE2=0
for arg in "$@"; do
    case "$arg" in
        --live-dictate) LIVE_DICTATE=1 ;;
        --wave2) TEST_WAVE2=1 ;;
        -h|--help)
            echo "Usage: sh $0 [--live-dictate] [--wave2]"
            exit 0
            ;;
    esac
done

TS_MS="$(date +%s)000"
SMOKE_TEXT="GAYLE_SMOKE_TEST_${TS_MS} | Topic: FLEET | Read-only harness check"

# Detect runner: if we are in Termux without shell UID, prefer rish if available
RUNNER=""
if [ "$(id -u)" -ne 2000 ] && [ "$(id -u)" -ne 0 ]; then
    if command -v rish >/dev/null 2>&1; then
        RUNNER="rish -c"
        echo "[INFO] Non-shell UID $(id -u) detected; wrapping privileged commands with rish."
    else
        echo "[WARN] Running as UID $(id -u) without rish. Privileged broadcasts (DUMP) and cmd clipboard may require ADB/Shizuku/Shevery."
    fi
else
    echo "[INFO] Running with privileged UID $(id -u)."
fi

run_cmd() {
    if [ -n "$RUNNER" ]; then
        $RUNNER "$1"
    else
        sh -c "$1"
    fi
}

echo "============================================================"
echo "1. PROBING INSTALLED GAYLE & BRIDGE PACKAGES"
echo "============================================================"

PACKAGES="dev.silver.burble app.cliphistory app.cliphistory.validation com.mobilerun.portal com.humming.keyboard com.humming.keyboard.debug com.shizuku.uninstaller com.hamondev.shevery moe.shizuku.privileged.api net.dinglisch.android.taskerm com.llamalab.automate"

INSTALLED_LIST="$(run_cmd 'pm list packages' 2>/dev/null || true)"

for pkg in $PACKAGES; do
    if echo "$INSTALLED_LIST" | grep -q "^package:${pkg}$"; then
        echo "  [INSTALLED] $pkg"
    else
        echo "  [MISSING]   $pkg"
    fi
done

echo ""
echo "============================================================"
echo "2. VERIFYING EXPORTED COMPONENTS & PROVIDERS"
echo "============================================================"

# Probe Mobilerun Portal ping (strictly read-only)
if echo "$INSTALLED_LIST" | grep -q "^package:com.mobilerun.portal$"; then
    echo "[TEST] MobilerunContentProvider ping:"
    run_cmd "content query --uri content://com.mobilerun.portal/ping" 2>&1 || true
fi

# Probe Burble HandoffProvider state (read-only)
if echo "$INSTALLED_LIST" | grep -q "^package:dev.silver.burble$"; then
    echo "[TEST] Burble HandoffProvider state:"
    run_cmd "content call --uri content://dev.silver.burble.handoff --method state" 2>&1 || true
fi

echo ""
echo "============================================================"
echo "3. CLIPBOARD HANDOFF TEST (WORKS TODAY -> CLIPHISTORY)"
echo "============================================================"

echo "[TEST] Writing smoke payload via 'cmd clipboard set'..."
if run_cmd "cmd clipboard set '${SMOKE_TEXT}'" 2>&1; then
    echo "  [OK] cmd clipboard set succeeded."
else
    echo "  [WARN] cmd clipboard set unavailable on this Android build; trying MobilerunContentProvider..."
    if echo "$INSTALLED_LIST" | grep -q "^package:com.mobilerun.portal$"; then
        run_cmd "content insert --uri content://com.mobilerun.portal/clipboard/set --bind text:s:'${SMOKE_TEXT}'" 2>&1 || true
    fi
fi

echo "[TEST] Reading clipboard back..."
READBACK="$(run_cmd 'cmd clipboard get' 2>/dev/null || true)"
if [ -n "$READBACK" ]; then
    echo "  [READBACK] $READBACK"
else
    if echo "$INSTALLED_LIST" | grep -q "^package:com.mobilerun.portal$"; then
        run_cmd "content query --uri content://com.mobilerun.portal/clipboard/get" 2>&1 || true
    fi
fi

echo ""
echo "============================================================"
echo "4. BURBLE DEBUG RECEIVER TEST (WORKS TODAY ON DEBUG BUILDS)"
echo "============================================================"

if echo "$INSTALLED_LIST" | grep -q "^package:dev.silver.burble$"; then
    echo "[TEST] Injecting synthetic transcript via dev.silver.burble/.DebugReceiver..."
    run_cmd "am broadcast -n dev.silver.burble/.DebugReceiver --es text '${SMOKE_TEXT}'" 2>&1 || true

    if [ "$LIVE_DICTATE" -eq 1 ]; then
        echo "[TEST] --live-dictate enabled: starting Burble mic for 3 seconds..."
        run_cmd "am broadcast -n dev.silver.burble/.DebugReceiver --es do start" 2>&1 || true
        sleep 3
        echo "[TEST] Stopping Burble mic..."
        run_cmd "am broadcast -n dev.silver.burble/.DebugReceiver --es do stop" 2>&1 || true
    else
        echo "[SKIP] Pass --live-dictate to test live microphone start/stop."
    fi
else
    echo "[SKIP] dev.silver.burble not installed."
fi

echo ""
echo "============================================================"
echo "5. GAYLE INTENT BUS CONTRACT v1.0 BROADCAST TESTS"
echo "============================================================"

echo "[TEST] Firing synthetic ACTION_TRANSCRIPT_CAPTURED (for Tasker / Automate listeners)..."
run_cmd "am broadcast -a com.gayle.rambler.ACTION_TRANSCRIPT_CAPTURED --es extra_text '${SMOKE_TEXT}' --es extra_source_app 'com.gayle.harness' --el extra_timestamp_ms ${TS_MS} --es extra_topic_tag 'FLEET'" 2>&1 || true

if [ "$TEST_WAVE2" -eq 1 ]; then
    echo "[TEST] Firing Wave 2 ACTION_STORE_CLIP -> app.cliphistory..."
    run_cmd "am broadcast -a com.gayle.clip.ACTION_STORE_CLIP -p app.cliphistory --es extra_text '${SMOKE_TEXT}' --es extra_tag 'FLEET' --ez extra_pin true" 2>&1 || true

    echo "[TEST] Firing Wave 2 ACTION_START_LISTEN -> dev.silver.burble..."
    run_cmd "am broadcast -a com.gayle.rambler.ACTION_START_LISTEN -p dev.silver.burble --es extra_topic_tag 'FLEET'" 2>&1 || true
    sleep 2
    echo "[TEST] Firing Wave 2 ACTION_STOP_LISTEN -> dev.silver.burble..."
    run_cmd "am broadcast -a com.gayle.rambler.ACTION_STOP_LISTEN -p dev.silver.burble" 2>&1 || true
else
    echo "[SKIP] Pass --wave2 after compiling Wave 2 Kotlin receivers in burble & cliphistory."
fi

echo ""
echo "============================================================"
echo "6. SHIZUKURUNNER EXEC BRIDGE PROBE (DRY CHECK)"
echo "============================================================"

if echo "$INSTALLED_LIST" | grep -q "^package:com.shizuku.uninstaller$"; then
    echo "  [READY] com.shizuku.uninstaller/.Exec is installed."
    echo "  Example Tasker/Automate command:"
    echo "    am start -n com.shizuku.uninstaller/.Exec --es content \"cmd clipboard set 'Hello from ShizukuRunner'\""
else
    echo "  [MISSING] com.shizuku.uninstaller not installed."
fi

echo ""
echo "[DONE] GAYLE Intent Bus harness completed."
