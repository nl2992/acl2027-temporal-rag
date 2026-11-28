#!/bin/bash
# Run round-2 model calls in order, waiting out Codex usage limits. Cached replies are skipped, so this is safe to rerun.
# Usage: src/pilot/exp2_run.sh "stage args" ...   e.g.  "exp2.py write newa" "exp2.py parse dev luna"
cd "$(dirname "$0")/../.."
for job in "$@"; do
  for try in 1 2 3 4 5 6 7 8 9 10 11 12; do
    log=$(python3 -B src/pilot/$job 2>&1); rc=$?
    echo "$log" | grep -vE '^(user|-{4,}|Reply)' | grep -E 'calls|questions|FAILED|usage limit|Error|saved' | sort -u | cut -c1-200
    [ $rc -eq 0 ] && break
    echo "$log" | grep -q 'usage limit' || { echo "STOP: $job failed for another reason"; echo "$log" | tail -20; exit 1; }
    echo "$(date +%H:%M) usage limit; retry $try in 20 minutes"; sleep 1200
  done
  [ $rc -eq 0 ] || { echo "STOP: gave up on $job"; exit 1; }
  echo "$(date +%H:%M) done: $job"
done
