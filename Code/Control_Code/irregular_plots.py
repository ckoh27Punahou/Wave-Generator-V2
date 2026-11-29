#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Plots the wedge motion (position, velocity, acceleration) for irregular waves
built from several regular waves, using calculate_composite from backend_functions.

Each setting lists, for every component wave:
    heights      wave height H_i in mm
    frequencies  frequency in Hz
    phases       phase in radians

Run:  python3 irregular_plots.py            (shows the plots)
      python3 irregular_plots.py --save     (also saves irregular_plots.png next to this file)
"""

import os
import sys

import numpy as np
import matplotlib.pyplot as plt

import backend_functions as backend

## Tank settings (mm)

depth = 80
starting_depth = 40
time_period = 10        ## seconds of motion to generate
subdivisions = 2000

## The same irregular presets the control panel offers (defined in backend_functions)

settings = {preset["name"]: preset for preset in backend.irregular_presets}


def surface_elevation(heights, frequencies, phases, time_values):
    ## Target water surface at the wedge, eta(t) = sum(H_i / 2 * cos(2 pi f_i t + phi_i)), in mm
    eta = np.zeros_like(time_values)
    for H, f, phi in zip(heights, frequencies, phases):
        eta += H / 2 * np.cos(2 * np.pi * f * time_values + phi)
    return eta


def main():
    figure, axes = plt.subplots(len(settings), 4, figsize = (18, 3.4 * len(settings)), squeeze = False)

    for row, (name, s) in enumerate(settings.items()):
        result = backend.calculate_composite(s["heights"], s["frequencies"], s["phases"],
                                             depth, starting_depth,
                                             time_period = time_period, subdivisions = subdivisions)
        if result is None:
            print(f"{name}: invalid input (lists have different lengths)")
            continue

        stroke, time_values = result
        velocity = np.gradient(stroke, time_values)
        acceleration = np.gradient(velocity, time_values)

        ok = backend.depth_check(stroke, starting_depth, depth)
        print(f"{name}: stroke {stroke.min() * 1000:.1f} to {stroke.max() * 1000:.1f} mm, "
              f"max speed {np.abs(velocity).max():.3f} m/s, "
              f"max accel {np.abs(acceleration).max():.2f} m/s^2, "
              f"depth check {'passed' if ok else 'FAILED'}")

        ax = axes[row]
        ax[0].plot(time_values, surface_elevation(s["heights"], s["frequencies"], s["phases"], time_values), color = "tab:blue")
        ax[1].plot(time_values, stroke * 1000, color = "tab:orange")
        ax[2].plot(time_values, velocity, color = "tab:green")
        ax[3].plot(time_values, acceleration, color = "tab:red")

        ax[0].set_ylabel(name, fontsize = 9, fontweight = "bold")

        for a in ax:
            a.set_xlim(0, time_period)
            a.grid(alpha = 0.3)

    titles = ["Target surface (mm)", "Wedge position (mm)", "Wedge velocity (m/s)", "Wedge acceleration (m/s²)"]
    for col, title in enumerate(titles):
        axes[0][col].set_title(title)
        axes[-1][col].set_xlabel("Time (s)")

    figure.suptitle(f"Irregular waves: depth {depth} mm, starting depth {starting_depth} mm")
    figure.tight_layout()

    if "--save" in sys.argv:
        path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "irregular_plots.png")
        figure.savefig(path, dpi = 120)
        print(f"Saved {path}")

    plt.show()


if __name__ == "__main__":
    main()
