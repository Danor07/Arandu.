#!/bin/bash
set -eu
mkdir "$1"
git clone --depth 1 --branch 23.0.0 https://github.com/mahmoud/boltons.git "$1/b0"
git clone --depth 1 --branch 26.2.0 https://github.com/mahmoud/boltons.git "$1/b1"
git clone --depth 1 --branch 4.6.0 https://github.com/python-humanize/humanize.git "$1/h0"
git clone --depth 1 --branch 4.14.0 https://github.com/python-humanize/humanize.git "$1/h1"
