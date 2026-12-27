#!/bin/bash
# shot.sh <out> jobs...   one hidden browser at a time on this laptop. Waits up to 9 minutes for its turn; a lock older than 5 minutes belongs to a job that died
for i in $(seq 1 270); do mkdir "$TEMP/browser.lock" 2>/dev/null && break; if [ -n "$(find "$TEMP/browser.lock" -maxdepth 0 -mmin +5 2>/dev/null)" ]; then rmdir "$TEMP/browser.lock" 2>/dev/null; continue; fi; perl -e 'select(undef,undef,undef,2)'; done
node work/lead/shots.js "$@" 2>&1 | cut -c1-3800; rmdir "$TEMP/browser.lock" 2>/dev/null
