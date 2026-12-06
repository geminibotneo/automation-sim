#!/bin/sh
# Deploy committed code to the Steam Deck and restart the game.
# The Deck's ~/automation-sim is a git checkout that accepts pushes
# (receive.denyCurrentBranch = updateInstead); uncommitted changes are not deployed.
set -e
cd "$(dirname "$0")"
git push deck HEAD:main
ssh deck@steamdeck 'systemctl --user restart automation-sim.service'
echo "Deployed $(git rev-parse --short HEAD) and restarted the game."
