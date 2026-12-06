#!/bin/sh
# Push the committed code to the Steam Deck, build the wiki there, restart the game.
# The wiki build is strict: a broken link or missing page stops the deploy before the restart.
# (Don't add -q to mkdocs: in quiet mode it doesn't count warnings, so --strict lets them through.)
set -e
cd "$(dirname "$0")"
git push deck HEAD:main
ssh deck@steamdeck 'set -e; cd ~/automation-sim
  .venv/bin/python tools/gen_docs.py
  NO_MKDOCS_2_WARNING=1 .venv/bin/mkdocs build --strict
  systemctl --user restart automation-sim.service'
echo "Deployed $(git rev-parse --short HEAD), built the wiki and restarted the game."
