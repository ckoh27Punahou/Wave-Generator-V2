#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Tue Sep  1 14:51:41 2026

@author: charliekoh
"""

import backend_functions as backend
import numpy as np

amplitude_list = []
frequency_list= []
phase_list = []

for i in range(1,2):
    amplitude_list.append(float(20/(2 ** (i-1))))    
    frequency_list.append(float(2*np.pi/i))
    phase_list.append(0)

depth = 80             ## mm
starting_depth = 40    ## mm
subdivisions = 500

stroke_series, time_series = backend.calculate_composite(amplitude_list, frequency_list, phase_list, depth, starting_depth, subdivisions = subdivisions)

backend.plot_time_series(stroke_series, time_series)
