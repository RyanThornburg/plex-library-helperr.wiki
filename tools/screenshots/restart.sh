#!/bin/bash
# restarts the screenshot server, pid kept in server.pid
W=$(dirname "$(readlink -f "$0")")
[ -f "$W/server.pid" ] && kill "$(cat "$W/server.pid")" 2>/dev/null && sleep 1
cd "$W/../../../plex-library-helperr"
nohup timeout 3600 .venv/bin/python "$W/serve.py" 8790 > "$W/serve.log" 2>&1 &
echo $! > "$W/server.pid"
for i in $(seq 1 60); do grep -q "READY\|Traceback" "$W/serve.log" && break; sleep 1; done
tail -1 "$W/serve.log"
