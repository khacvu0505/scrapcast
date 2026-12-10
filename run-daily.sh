#!/bin/sh
# ScrapCast daily run on this Mac: fetch world prices, rebuild the evidence report and the page, open it.
# Usage:  sh ~/Documents/scrapcast/run-daily.sh
set -e
cd "$(dirname "$0")"
./.venv/bin/python -m scrapcast.cli collect
./.venv/bin/python -m scrapcast.cli report
./.venv/bin/python -m scrapcast.cli site
open site/index.html
