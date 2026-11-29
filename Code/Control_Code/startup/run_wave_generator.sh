#!/usr/bin/env bash
# Activates the conda environment and starts the wave generator control panel.
# systemd runs this at boot (see install_service.sh); you can also run it by hand.

set -e

CONDA_ENV="${CONDA_ENV:-wave}"     # name of the conda environment to activate

STARTUP_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CODE_DIR="$(dirname "$STARTUP_DIR")"   # Code/Control_Code

# systemd does not read ~/.bashrc, so load conda's shell functions directly.
for base in "$HOME/miniforge3" "$HOME/mambaforge" "$HOME/miniconda3" "$HOME/anaconda3" /opt/conda; do
    if [ -f "$base/etc/profile.d/conda.sh" ]; then
        source "$base/etc/profile.d/conda.sh"
        break
    fi
done

if ! command -v conda > /dev/null; then
    echo "conda not found - edit the list of folders in $0" >&2
    exit 1
fi

conda activate "$CONDA_ENV"

cd "$CODE_DIR"
exec python -u firmware_build_v1.py    # -u: print() output shows up in the system log straight away
