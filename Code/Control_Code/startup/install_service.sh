#!/usr/bin/env bash
# Run this once on the Raspberry Pi to make the wave generator start whenever the Pi powers on.
#
#   bash install_service.sh            (conda environment called "wave")
#   bash install_service.sh myenv      (a different environment name)
#
# Undo with:  sudo systemctl disable --now wave-generator

set -e

CONDA_ENV="${1:-wave}"
RUN_USER="${SUDO_USER:-$USER}"
STARTUP_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
LAUNCHER="$STARTUP_DIR/run_wave_generator.sh"

chmod +x "$LAUNCHER"

# Let the user reach the GPIO pins, the I2C screen and the ODESC serial port without root.
for group in gpio i2c dialout; do
    if getent group "$group" > /dev/null; then
        sudo usermod -aG "$group" "$RUN_USER"
    fi
done

sudo tee /etc/systemd/system/wave-generator.service > /dev/null << EOF
[Unit]
Description=Wave Generator control panel
After=multi-user.target
StartLimitIntervalSec=0

[Service]
Type=simple
User=$RUN_USER
Environment=CONDA_ENV=$CONDA_ENV
ExecStart=$LAUNCHER
Restart=on-failure
RestartSec=5

[Install]
WantedBy=multi-user.target
EOF

sudo systemctl daemon-reload
sudo systemctl enable wave-generator.service

echo "Installed. The wave generator will start on the next boot."
echo "Start it now:   sudo systemctl start wave-generator"
echo "Watch the log:  journalctl -u wave-generator -f"
