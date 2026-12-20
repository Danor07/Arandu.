#!/bin/bash
set -eu
mkdir "$1"
git clone --depth 1 --branch v10.8.0 https://github.com/more-itertools/more-itertools.git "$1/m"
git clone --depth 1 --branch 26.2.0 https://github.com/mahmoud/boltons.git "$1/b"
git clone --depth 1 --branch 4.14.0 https://github.com/python-humanize/humanize.git "$1/h"
