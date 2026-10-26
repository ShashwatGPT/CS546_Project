#!/bin/zsh
# Start `ollama serve` with exactly the server settings in environment.lock.json, detached, logging to
# runs/logs/ollama.log, and wait until it answers. Refuses to start if another `ollama serve` is running (its settings
# could differ) or if the installed Ollama is not the pinned version. Then run examples/check_environment.py.
#
#   zsh examples/start_ollama.sh
cd "$(dirname "$0")/.."
want=$(/usr/bin/python3 -c "import json; print(json.load(open('environment.lock.json'))['ollama']['version'])")
have=$(ollama --version 2>/dev/null | grep -o '[0-9][0-9.]*' | tail -1)
[ "$have" = "$want" ] || { echo "Ollama $have is installed; the setting needs $want (TODOs.md, section 0)"; exit 1; }
if pgrep -f "ollama serve" > /dev/null; then
  echo "an ollama serve is already running (pid $(pgrep -f 'ollama serve' | head -1)); stop it first: pkill -f 'ollama serve'"
  exit 1
fi
mkdir -p runs/logs
eval "$(/usr/bin/python3 - <<'EOF'
import json
for key, value in json.load(open("environment.lock.json"))["ollama"]["server_env"].items():
    print(f"unset {key}" if value is None else f"export {key}={value}")
EOF
)"
nohup ollama serve >> runs/logs/ollama.log 2>&1 &
for i in {1..30}; do
  curl -s localhost:11434/api/version > /dev/null && { echo "ollama serve $want is up (pid $!)"; exit 0; }
  sleep 1
done
echo "ollama serve did not answer within 30 s; see runs/logs/ollama.log"; exit 1
