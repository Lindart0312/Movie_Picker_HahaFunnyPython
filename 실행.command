#!/bin/zsh
cd "$(dirname "$0")" || exit 1
mkdir -p output
if [[ ! -x .venv/bin/python ]]; then
    python3 -m venv .venv || exit 1
fi
if ! .venv/bin/python -c "import pandas, matplotlib.pyplot" 2>/dev/null; then
    .venv/bin/python -m pip install -r requirements.txt || exit 1
fi
.venv/bin/python start.py
printf '\n종료하려면 Enter를 누르세요. '
read answer
