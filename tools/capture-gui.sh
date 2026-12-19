#!/usr/bin/env bash
# Drives STEPSS GUI through one complete session and captures every figure the
# documentation uses, in one theme. Run it twice, light and dark.
#
#   capture-gui.sh light
#   capture-gui.sh dark
#
# The window is pinned to 1600x760 by seeded preferences, so every coordinate
# below is a fixed point in that window and both runs traverse the same pixels.
# Windows the application opens by itself are found by name and measured at
# capture time, never assumed.

set -u
THEME=${1:-light}
WORK="${SHOT_WORK:-${TMPDIR:-/tmp}/stepss-shots}"
EXAMPLES=$HOME/stepss-examples
CASE="$EXAMPLES/kundur-two-area"
SRC="${STEPSS_SRC:-$(cd "$(dirname "$0")/../.." && pwd)}"   # the umbrella checkout

source "$WORK/shotlib.sh"
# shot names carry the theme as a subdirectory; OUT stays the shots root
mkdir -p "$OUT/$THEME"

# Window origin, and the offset from window coordinates to screen coordinates.
# Zero, because the window is maximised to the whole screen and openbox gives
# it no frame; window coordinates and screen coordinates are the same thing.
WX=0
WY=0
c() { click $((WX + $1)) $((WY + $2)); }   # click at window coordinates

# --- fixed points in the 1600x760 window ------------------------------------
MENU_FILE_X=20;   MENU_FILE_Y=47
MENU_TOOLS_X=65;  MENU_TOOLS_Y=47
FILE_EXAMPLES_X=81; FILE_EXAMPLES_Y=130
TAB_Y=79
TAB_SYSDATA=54; TAB_OBS=161; TAB_PF=302; TAB_DYN=469; TAB_ANA=588; TAB_CG=669
BANNER_DISMISS_X=1543; BANNER_DISMISS_Y=82
OBS_TYPE1_X=103; OBS_TYPE1_Y=166
OBS_NAME1_X=900; OBS_NAME1_Y=166
OBS_NAME2_X=900; OBS_NAME2_Y=196
OBS_WIZ_X=24;    OBS_WIZ_Y=402
# The action bars sit in BorderLayout.SOUTH, so this one is measured from the
# bottom of the window and moves with its height: 54 px up from 830. Every
# other coordinate here is anchored at the top and does not. This is the line
# to change if the screen size in shotlib.sh ever does.
BTN_Y=776
PF_RUN=76; PF_BUSOV=637; PF_BRANCH=761; PF_GEN=903; PF_BAL=1274
DYN_RUN=105
ANA_EXTRACT=78; ANA_SSA=145
CG_LOAD=99; CG_RUN=256

banner() { echo; echo "=== $* ==="; }

# ---------------------------------------------------------------- 1. licence
banner "$THEME: launch"
rm -rf "$CASE"
mkdir -p "$EXAMPLES"
"$WORK/launch.sh" "$THEME" first >/dev/null
L=$(wait_win "License Agreement" 60) || exit 1
sleep 2
shot "$THEME/gui-license" "$L" 1.0
click_in "$L" 589 548          # Accept
sleep 4

M=$(wait_win "^STEPSS" 40) || exit 1
sleep 3
echo "main window: $(xdotool getwindowgeometry --shell "$M" | tr '\n' ' ')"

# ------------------------------------------------------- 2. open the example
banner "$THEME: open example"
raise_win "$M"
c $MENU_FILE_X $MENU_FILE_Y; sleep 1
c $FILE_EXAMPLES_X $FILE_EXAMPLES_Y; sleep 3
E=$(wait_win "Open Examples" 30) || exit 1
sleep 1.5
shot "$THEME/gui-open-examples" "$E" 1.0
click_in "$E" 530 542          # Open example

# STEPSS asks where to keep examples the first time it needs a root, and it
# asks AFTER Open example rather than before, so this cannot be answered up
# front. Nothing in the preferences answers it either: examplesDirectory is
# one of the keys the application stopped reading, in the same pass that took
# the window geometry, so the seed that used to cover this is inert. Without
# this block the chooser simply stays up, every later click lands in the
# window behind it, and the run captures thirteen figures of an empty case
# before failing on the fourteenth.
C=$(wait_win "Choose a directory to keep examples in" 20) && {
    click_in "$C" 345 262      # the Folder name field
    xdotool key ctrl+a; sleep 0.3
    type_text "$EXAMPLES"
    click_in "$C" 462 337      # Open
    sleep 4
}
# The banner clears itself after 12 s, and the chooser above has already
# spent 4 of them, so the shot has to come early.
sleep 3

M=$(win "^STEPSS")
shot "$THEME/gui-example-banner" "$M" 1.5
raise_win "$M"
c $BANNER_DISMISS_X $BANNER_DISMISS_Y; sleep 1.5
shot "$THEME/gui-system-data" "$M" 1.0

cp "$SRC/stepss-ramses/models/exc/ieee/exc_AC1C.txt" "$CASE/" 2>/dev/null

# ----------------------------------------------------------- 3. observables
banner "$THEME: observables"
raise_win "$M"
c $TAB_OBS $TAB_Y; sleep 1.2
c $OBS_TYPE1_X $OBS_TYPE1_Y; key Escape; key Down; key Return; sleep 0.6
c $OBS_NAME1_X $OBS_NAME1_Y; type_text "G1"
c $OBS_NAME2_X $OBS_NAME2_Y; type_text "9"
sleep 0.8
shot "$THEME/gui-observables" "$M" 1.0

# The picker panel is taller than the rest of the tab needs, and the window
# can no longer be grown for it: it is maximised, so its size is the screen's.
# The screen is 830 rather than 760 for exactly this figure, and every other
# one is that tall too as a result.
c $OBS_WIZ_X $OBS_WIZ_Y; sleep 1.2
c 446 480; type_text "9";  c 783 480; sleep 1     # Buses:  add bus 9
c 446 606; type_text "G1"; c 783 606; sleep 1.5   # Sync machines: add G1
shot "$THEME/gui-observable-picker" "$M" 1.0
c $OBS_WIZ_X $OBS_WIZ_Y; sleep 1                  # untick

# ------------------------------------------------------------ 4. power flow
banner "$THEME: power flow"
raise_win "$M"
c $TAB_PF $TAB_Y; sleep 1
c $PF_RUN $BTN_Y; sleep 16

D=$(win "One-line diagram") && {
    shot "$THEME/gui-one-line-diagram" "$D" 2.0
    xdotool windowminimize "$D"; sleep 1
}
raise_win "$M"
shot "$THEME/gui-power-flow" "$M" 1.0

for pair in "$PF_BUSOV:gui-bus-overview" "$PF_BRANCH:gui-branch-flows" \
            "$PF_GEN:gui-generators-svcs" "$PF_BAL:gui-power-balance"; do
    x=${pair%%:*}; name=${pair##*:}
    raise_win "$M"
    c "$x" $BTN_Y; sleep 2.5
    shot "$THEME/$name" "$M" 1.0
done

# ----------------------------------------------------- 5. dynamic simulation
banner "$THEME: dynamic simulation"
raise_win "$M"
c $TAB_DYN $TAB_Y; sleep 1
c $DYN_RUN $BTN_Y; sleep 20

R=$(win "Run-time curves") && {
    shot "$THEME/gui-runtime-curves" "$R" 2.0
    xdotool windowminimize "$R"; sleep 1
}
raise_win "$M"
shot "$THEME/gui-dynamic-simulation" "$M" 1.0

# ------------------------------------------------------------- 6. analysis
banner "$THEME: analysis"
raise_win "$M"
c $TAB_ANA $TAB_Y; sleep 1.2
shot "$THEME/gui-analysis" "$M" 1.0

c $ANA_EXTRACT 172; sleep 6
P=$(wait_win "Select Observables" 30) || exit 1
sleep 1.5
click_in "$P" 142 58; sleep 1.2      # Category
click_in "$P" 118 155; sleep 1.5     # SYNC
click_in "$P" 30 102; sleep 0.6      # G1
click_in "$P" 260 342; sleep 1.5     # Add  (list empty: button sits low)
click_in "$P" 30 142; sleep 0.6      # G3
click_in "$P" 260 307; sleep 1.5     # Add  (one row present: button moved up)
shot "$THEME/gui-select-observables" "$P" 1.0
click_in "$P" 398 540; sleep 10      # Plot

C=$(wait_win "^Curves" 30) && {
    xdotool windowsize "$C" 1000 600; sleep 2
    shot "$THEME/gui-plot" "$C" 2.0
    xdotool windowminimize "$C"; sleep 1
}

banner "$THEME: small-signal analysis"
raise_win "$M"
c $ANA_SSA 315; sleep 35
S=$(wait_win "Small-signal results" 60) && {
    sleep 3
    # The modes table sits below three filter rows and a count line now, so
    # its first data row is at y=231 rather than 148, and rows are 22 px
    # apart. The 0.62 Hz mode is the fifth of the seven in the band.
    click_in "$S" 250 319; sleep 2.5     # the 0.62 Hz inter-area mode
    shot "$THEME/gui-ssa-results" "$S" 1.5
    xdotool windowminimize "$S"; sleep 1
}

# -------------------------------------------------------------- 7. codegen
banner "$THEME: codegen"
raise_win "$M"
c $TAB_CG $TAB_Y; sleep 1
c $CG_LOAD $BTN_Y; sleep 4
F=$(wait_win "Choose Data File" 30) && {
    click_in "$F" 350 263
    type_text "$CASE/exc_AC1C.txt"
    sleep 0.6
    click_in "$F" 463 337
    sleep 5
}
raise_win "$M"
c $CG_RUN $BTN_Y; sleep 12
shot "$THEME/gui-codegen" "$M" 1.0

# ---------------------------------------------------- 8. menus, status bar
banner "$THEME: menus and status bar"
raise_win "$M"
c $MENU_FILE_X $MENU_FILE_Y; sleep 1.5
shot_region "$THEME/gui-file-menu" $WX $WY 700 400
key Escape; sleep 0.8
c $MENU_TOOLS_X $MENU_TOOLS_Y; sleep 1.5
shot_region "$THEME/gui-tools-menu" $WX $WY 700 460
key Escape; sleep 0.8
shot_region "$THEME/gui-status-bar" $WX $((WY + 794)) 1600 36

banner "$THEME: done"
kill -9 "$(cat "$WORK/app.pid")" 2>/dev/null
sleep 2
ls -la "$OUT/$THEME" | tail -30
