#!/bin/bash
# Reruns every money and test script in the right order after a number changes. Run from the project root: bash work/lead/refresh.sh [first step]
# Steps on one line have no need of each other and run at the same time. Stops at the first failure. Logs: $TEMP/refresh/<step>.txt
# Not in here, because they take minutes and change only when the network or the traffic does: legs/branch_day.py, pilot/days.py, worries/shut_own.py, legs/running.py (traffic), legs/power/day_plan.py and worn.py (power)
cd "$(dirname "$0")/../.." || exit 1; L="$TEMP/refresh"; mkdir -p "$L"; FROM="${1:-}"; GO=$([ -z "$FROM" ] && echo 1)
step() { # every argument is one script with its own arguments
  [ -z "$GO" ] && { for s in "$@"; do [[ "$s" == *"$FROM"* ]] && GO=1; done; }; [ -z "$GO" ] && return; local t=$SECONDS pids=() names=() bad=0
  for s in "$@"; do local n=$(echo "${s%% *}" | tr '/' '_'); python3 $s > "$L/$n.txt" 2>&1 & pids+=($!); names+=("$n"); done
  for i in "${!pids[@]}"; do wait "${pids[$i]}" || { bad=1; echo "FAILED ${names[$i]}"; tail -5 "$L/${names[$i]}.txt" | cut -c1-400; }; done
  echo "$((SECONDS - t)) s  $*"; [ $bad = 1 ] && exit 1; }
W=work/lead
# since December 26, 2026 the plan is the first line and two branches: their price, their traffic's air drag and their power come first
step "$W/legs/plan.py" "$W/legs/drag.py"
step "work/money-analyst/costs.py" "$W/legs/power/line_power.py"
step "$W/china/mill.py"
step "$W/china/beat.py"
step "$W/china/reach.py" "$W/pilot/marks.py"
step "$W/route/dates.py"
step "work/build-planner/factories_first.py --fresh"
step "$W/route/route.py"
step "$W/fix3/fixes.py"
step "$W/money5/money5.py"
step "$W/settle5.py" "$W/north_yard/farther.py"
step "$W/settle6/sea_money.py" "$W/settle6/total.py"
step "$W/worries/ideas_money.py" "$W/worries/accounts.py"
step "$W/worries/ideas_money2.py"
step "$W/settle6/cleveland.py" "$W/settle6/cars.py" "$W/tax/megalopolis.py"
step "$W/tax/counties.py"
step "$W/china/factories.py" "$W/ramp/ramp.py"
step "$W/china/power.py"
step "$W/legs/legs.py" "$W/legs/after.py"
step "$W/pilot/pilot.py"
step "$W/legs/branches.py"
step "$W/china/chain.py"
step "$W/settle6/write.py"
step "$W/settle6/sheet.py"
step "$W/route/fire_reach.py"
step "$W/worries/sheet.py"
step "$W/china/sheet.py"
step "$W/route/sheet.py"
step "work/research-center/center.py check"
step "$W/center/sheet.py"
step "$W/legs/legs.py"
step "$W/legs/branches.py"
step "$W/legs/sheet.py"
step "$W/pilot/pilot.py"
step "$W/pilot/sheet.py"
step "web/build_map.py"
step "web/build_facts.py" "web/build_china.py"
echo "all of it, $SECONDS seconds"
