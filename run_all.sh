#!/bin/bash
# Runs every simulation. If something stops it, start it again and it carries on.

# go to the folder this script is in
cd "$(dirname "$0")"

# xargs gives each line below to run.sh. -P is how many to keep going at once
# the columns are: shape, walls, turbulence model, mesh size, fan speed in Hz
xargs -P ${ATONCE:-7} -L 1 ./run.sh <<LIST
large-cylinder tunnel transition
large-cylinder open transition
large-cylinder tunnel turbulent
large-cylinder open turbulent
plate-across tunnel transition
plate-across open transition
small-cylinder tunnel transition
small-cylinder open transition
small-cylinder tunnel turbulent
plate-along tunnel transition
plate-along open transition
plate-along tunnel turbulent
airfoil tunnel transition
airfoil open transition
airfoil tunnel turbulent
airfoil-reversed tunnel transition
airfoil-reversed open transition
airfoil-reversed tunnel turbulent
airfoil tunnel transition 1 10
airfoil-reversed tunnel transition 1 10
plate-along tunnel transition 1 10
large-cylinder tunnel transition 1.4
plate-along tunnel transition 0.7
airfoil tunnel transition 0.7
airfoil-reversed tunnel transition 0.7
LIST
