#!/usr/bin/env bash
# Rebuild Milestones 1-4. Pass --offline to reuse the downloaded data in data/raw/.
set -euo pipefail
cd "$(dirname "$0")/src"
OFFLINE="${1:-}"
[[ "$OFFLINE" == "--offline" ]] || python fetch_data.py
python build_datasets.py
python render_map.py
python m2_vector_model.py
if [[ "$OFFLINE" == "--offline" ]]; then python m3_raster_data.py; else M3_REFETCH=1 python m3_raster_data.py; fi
python m4_quality.py
