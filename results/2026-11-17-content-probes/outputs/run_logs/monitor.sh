#!/bin/bash
# Watch the probe run every 2 minutes; stop it on a heat warning or under 15% free memory. Usage: monitor.sh PID ANSWERS LOG
PID=$1; ANS=$2; LOG=$3
while kill -0 "$PID" 2>/dev/null; do
  T=$(TZ=America/New_York date '+%-I:%M %p')
  L=$(sysctl -n vm.loadavg | awk '{print $2}')
  F=$(memory_pressure | awk -F': ' '/free percentage/ {gsub("%","",$2); print $2}')
  TH=$(pmset -g therm | grep -v '^Note' | grep -c '=')
  C=$(ps -A -o ppid=,pid=,%cpu= | awk -v p="$PID" '$1==p || $2==p {s+=$3} END {printf "%.0f", s}')
  N=$( [ -f "$ANS" ] && wc -l < "$ANS" | tr -d ' ' || echo 0)
  echo "$T load $L free ${F}% heat warnings $TH | probe CPU ${C}% | answers $N" >> "$LOG"
  if [ "$TH" -gt 0 ] || [ "${F:-100}" -lt 15 ]; then
    echo "$T STOP: heat warning or low memory" >> "$LOG"; pkill -P "$PID"; kill "$PID"; break
  fi
  sleep 120
done
