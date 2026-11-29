#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import numpy as np
## import RPi.GPIO as GPIO
import matplotlib.pyplot as plt

import time
import warnings
## import objects

wedge_angle = 65

## Distance Input in mm (linear)
## Pulley Module is in mm

def linear_to_rotations(distance, pulley_teeth = 30, pulley_module = 2):
    rotations = distance / (pulley_teeth * pulley_module) 
    return rotations

def rotations_to_linear(rotations, pulley_teeth = 30, pulley_module = 2):
    distance = rotations * pulley_teeth * pulley_module
    return distance

def home(motor, limit_switch_1, limit_switch_2):
    
    limit_switch_1_input = 0
    limit_switch_2_input = 0
    
    zero_position_1 = 0
    zero_position_2 = 0
    
    motor.clear_errors()
    motor.closed_loop()
    
    motor.set_velocity_mode()
    
    motor.set_velocity(-2.5)
    
    while limit_switch_1_input == 0 and limit_switch_2_input == 0:
        limit_switch_1_input = limit_switch_1.check_switch()
        limit_switch_2_input = limit_switch_2.check_switch()
    
    motor.set_velocity(0)    
    zero_position_1 = motor.feedback()[0]
    
    motor.set_velocity(1)
    time.sleep(1)
    
    motor.set_velocity(-0.5)
    
    limit_switch_1_input = 0
    limit_switch_2_input = 0

    while limit_switch_1_input == 0 and limit_switch_2_input == 0:
        limit_switch_1_input = limit_switch_1.check_switch()
        limit_switch_2_input = limit_switch_2.check_switch()
    
    motor.set_velocity(0)
    zero_position_2 = motor.feedback()[0]
    
    return (zero_position_2 + zero_position_1)/2

def time_series(stroke_values, time_values):
    
    stroke_values = np.array(stroke_values)
    time_values = np.array(time_values)
    
    linear_time = np.linspace(time_values.min(), time_values.max(), len(time_values))
    set_order = np.argsort(time_values)
    interpolated_stroke_values = np.interp(linear_time, time_values[set_order], stroke_values[set_order])
    
    return interpolated_stroke_values, linear_time

def iterative_solver(f, D):
    g = 9.81
    T = 1/f
    L0 = (g * T ** 2) / (2 * np.pi)
    L = L0

    for i in range(10000):
        newGuess = L0 * np.tanh(2 * np.pi * D / L)

        if abs(newGuess - L) < 1e-6:
            return newGuess
        
        L = 0.5 * (L + newGuess)

    return L

## Input is in mm, degrees, and hertz

def calculate_linear(frequency, starting_depth, height, depth, time_length = 10, angle = wedge_angle, subdivisions = 500):
    
    starting_depth = starting_depth / 1000
    height = height / 1000
    depth = depth / 1000
    angle = angle * np.pi / 180
    
    L = iterative_solver(frequency, depth)
    K = 2 * np.pi / L
    T = 1/frequency
    v = L/T

    ## x runs over exactly one wavelength (m), so one block of the time series lasts exactly one period
    step_length = L / subdivisions
    
    C = []

    S = []
    t = []
    
    for i in range(0, subdivisions + 1): 
        C.append(i * step_length)
        
    for i in C:
        first_expression = height / (K * np.tan(angle)) * np.sin(K * i)
        second_expression = height ** 2 * np.cos(K * i) ** 2 / 4
        final_expression = -starting_depth + np.sqrt(first_expression + second_expression + starting_depth ** 2)
        S.append(final_expression)
        
        first_expression = i/v
        second_expression = np.tan(angle) / v * (final_expression + height/2 * np.cos(K * i))
        final_expression = first_expression + second_expression
        t.append(final_expression)
        
    stroke_values = time_series(S, t)[0]
    time_values = time_series(S, t)[1]
    
    ## Number of whole periods to generate (time_length = periods * T gives exactly that many)
    repeats = max(1, int(round(time_length / T)))

    ## The last point of one period is the first point of the next, so drop it before tiling
    one_period_stroke = stroke_values[:-1]
    one_period_time = time_values[:-1]

    repeated_stroke_values = np.concatenate([one_period_stroke] * repeats + [stroke_values[-1:]])
    repeated_time_values = np.concatenate([one_period_time + T * i for i in range(repeats)] + [time_values[-1:] + T * (repeats - 1)])

    return repeated_stroke_values, repeated_time_values

## Input is in mm, degrees, and seconds

def calculate_soliton(starting_depth, height, depth, angle = wedge_angle, time_period = 10, subdivisions = 500):
    starting_depth = starting_depth / 1000
    height = height / 1000
    depth = depth / 1000
    angle = angle * np.pi / 180
    
    step_length = time_period / subdivisions
    
    K = np.sqrt(3 * height / (4 * depth ** 3))
    v = np.sqrt(9.81 * (depth + height))
    
    C = []

    S = []
    t = []
    
    for i in range(0, subdivisions + 1): 
        C.append(i * step_length)
        
    for i in C:
        first_expression = (4 * height) / (K * np.tan(angle)) * (1 / (np.e ** (-2 * np.pi) + 1) - 1 / (np.e ** (2 * K * i - 2 * np.pi) + 1))
        second_expression = 2 * height ** 2 / (np.cosh(K * i - np.pi) ** 4 * 2)
        final_expression = np.sqrt(first_expression + second_expression + starting_depth ** 2) - starting_depth
        S.append(final_expression)
        
        first_expression = i/v
        second_expression = (np.tan(angle)/v) * (final_expression + height / (np.cosh(K * i - np.pi) ** 2))
        final_expression = first_expression + second_expression
        t.append(final_expression)
        
    stroke_values = time_series(S, t)[0]
    time_values = time_series(S, t)[1]
        
    return stroke_values, time_values

## Inputs are all in mm

def calculate_composite(amplitude_list, frequency_list, phase_list, depth, starting_depth, angle = wedge_angle, time_period = 10, subdivisions = 500):
    
    ## amplitude_list holds the wave HEIGHT H_i of each component (mm), as in Eq. (27):
    ## eta(x) = sum(H_i / 2 * cos(k_i * x + phi_i)). frequency_list is in Hz, phase_list in radians.

    if not (len(amplitude_list) == len(frequency_list) == len(phase_list)) or len(amplitude_list) == 0:
        ## Invalid Input
        return None

    angle = angle * np.pi / 180
    depth = depth / 1000
    starting_depth = starting_depth / 1000

    heights = np.array(amplitude_list, dtype = float) / 1000
    frequencies = np.array(frequency_list, dtype = float)
    phases = np.array(phase_list, dtype = float)

    ## Wave number of every component (solved once, not once per point)

    wave_numbers = np.array([2 * np.pi / iterative_solver(f, depth) for f in frequencies])

    ## Calculates the "reference" wave velocity used in equation 28 (velocity of the largest component)

    peak_index = int(np.argmax(heights))
    reference_wave_velocity = frequencies[peak_index] * 2 * np.pi / wave_numbers[peak_index]

    ## x is a distance along the wave (m). To get time_period seconds of motion, the profile
    ## has to cover reference_wave_velocity * time_period metres of wave.

    x = np.linspace(0, reference_wave_velocity * time_period, subdivisions + 1)

    ## Rows = points along x, columns = wave components

    phase_matrix = np.outer(x, wave_numbers) + phases

    ## Volume under the wave between the wedge and x: integral of eta from 0 to x.
    ## The sin(phi_i) term makes the integral start at zero when the phases are not 0.

    wave_volume = np.sum(heights / (2 * wave_numbers) * (np.sin(phase_matrix) - np.sin(phases)), axis = 1)
    eta = np.sum(heights / 2 * np.cos(phase_matrix), axis = 1)

    ## Eq. (28) divided through by tan(theta) / 2:
    ## S^2 + 2 b S = 2 / tan(theta) * wave_volume + eta^2

    square_root_value = 2 / np.tan(angle) * wave_volume + eta ** 2 + starting_depth ** 2

    if np.any(square_root_value < 0):
        warnings.warn("calculate_composite: the wedge cannot produce this wave at this starting depth "
                      "(negative value under the square root). Those points were dropped.")

    valid = square_root_value >= 0

    S = -starting_depth + np.sqrt(square_root_value[valid])
    t = x[valid] / reference_wave_velocity + np.tan(angle) / reference_wave_velocity * (S + eta[valid])

    ## Resample onto evenly spaced time values, the same as calculate_linear and calculate_soliton

    return time_series(S, t)
## Irregular wave presets (checked at a 65 degree wedge, 80 mm water depth, 40 mm starting depth)
## Irregular wave presets (checked at 80 mm water depth, 40 mm starting depth)
## heights in mm (wave height H_i), frequencies in Hz, phases in radians
## Names are kept to 17 characters so they fit on the 20 character LCD after "A) "

irregular_presets = [
    {"name": "Narrow band",
     "heights": [10, 7, 4], "frequencies": [0.9, 1.0, 1.1], "phases": [0, 2.1, 4.2]},
    {"name": "Wide band",
     "heights": [7.5, 5, 3.5, 2], "frequencies": [0.6, 0.9, 1.3, 1.8], "phases": [0, 1.3, 3.0, 5.1]},
    {"name": "Wave groups",
     "heights": [9, 9, 3.5], "frequencies": [0.95, 1.05, 1.6], "phases": [0, 0, 1.5]},
    {"name": "Swell + chop",
     "heights": [9, 3.5, 2.5, 2], "frequencies": [0.5, 1.4, 1.8, 2.2], "phases": [0, 0.8, 2.7, 4.4]},
]

## "Periods" of an irregular wave are counted using its largest component

def irregular_period(preset):
    peak_index = int(np.argmax(preset["heights"]))
    return 1 / preset["frequencies"][peak_index]

## Formatting == False --> returns a series in the order of max, min (constraints met)
## Formatting == True --> returns either a 1 or 0. 1 means that both constraints were met, 0 means that one or neither were met.

def depth_check(stroke_series, starting_depth, depth, formatting = True):
    
    starting_depth = starting_depth / 1000
    depth = depth / 1000
    
    max_depth = np.nanmax(stroke_series) + starting_depth
    min_depth = np.nanmin(stroke_series)
    
    max_constraint = 0
    min_constraint = 0
    
    if max_depth < depth:
        max_constraint = 1
    if np.abs(min_depth) < np.abs(starting_depth):
        min_constraint = 1
        
    if formatting == True:
        if max_constraint and min_constraint:
            return 1
        else:
            return 0
    else:
        return max_constraint, min_constraint

## Calculates the maximum amplitude of the wave given a depth and a starting depth
## If the depth and starting depth conditions are invalid, it returns None

def calculate_max_amplitude_linear(frequency, starting_depth, height, depth, time_length = 10, subdivisions = 500):
    quantity_1 = height ** 2 / 2
    quantity_2 = starting_depth ** 2
    quantity_3 = depth ** 2 - starting_depth ** 2
    
    stroke_values = calculate_linear(frequency, starting_depth, height, depth, subdivisions = subdivisions)[0]
    
    if quantity_2 > quantity_3:
        return None
    
    if quantity_1 < quantity_2 < quantity_3 and depth_check(stroke_values, starting_depth, depth):
        return height
    
    ## Lower the height 0.1 mm at a time until the wedge can make the wave
    while (quantity_1 > quantity_2 or depth_check(stroke_values, starting_depth, depth) == False) and height > 0:

         height -= 0.1

         quantity_1 = height ** 2 / 2
         quantity_2 = starting_depth ** 2
         stroke_values = calculate_linear(frequency, starting_depth, height, depth, subdivisions = subdivisions)[0]

    if height <= 0:
        return None

    return height

def calculate_max_amplitude_soliton(starting_depth, height, depth, angle = wedge_angle, subdivisions = 500):
    ## angle stays in degrees here because calculate_soliton converts it to radians itself
    tan_angle = np.tan(angle * np.pi / 180)

    if depth ** 2 - starting_depth ** 2 <= 0 or height <= 0:
        return None

    def constraints_met(h):
        ## Eq. (24) and Eq. (26) from the paper, plus the depth check on the actual stroke
        quantity_1 = 8 * depth / (depth ** 2 - starting_depth ** 2) * np.sqrt(h * depth / 3)
        quantity_3 = 1.5 * np.sqrt(depth / h) ** 3
        stroke_values = calculate_soliton(starting_depth, h, depth, angle, subdivisions = subdivisions)[0]
        return quantity_1 < tan_angle < quantity_3 and depth_check(stroke_values, starting_depth, depth)

    ## Lower the height 0.1 mm at a time until the wedge can make the wave
    while height > 0 and not constraints_met(height):
        height -= 0.1

    if height <= 0:
        return None

    return height

def smooth_graphs(arr, w=25):
    return np.convolve(arr, np.ones(w)/w, mode='same')

def plot_time_series(stroke, time_values, period = 10, v = 0, a = 0):
    
    velocity = np.gradient(stroke, time_values)
    acceleration = np.gradient(velocity, time_values)
    
    figure, axes = plt.subplots(1, 3)
    
    axes[0].plot(time_values, stroke)
    axes[1].plot(time_values, velocity)
    axes[2].plot(time_values, acceleration)
    
    axes[0].set_title('Time versus Position')
    axes[1].set_title('Time versus Velocity')
    axes[2].set_title('Time versus Acceleration')
    
    axes[0].set_ylabel('Position (m)')
    axes[1].set_ylabel('Velocity (m/s)')
    axes[2].set_ylabel('Acceleration (m/s^2)')
    
    for i in axes:
        i.set_xlabel('Time (s)')
        i.set_xlim(0, period)
        
    plt.show()
    
## Motor direction: +1 means positive motor turns move the wedge UP (shallower).
## Homing drives the motor in the negative direction onto the limit switches, so with +1 the
## home position is the wedge's deepest point. If the wedge moves the wrong way, change this to -1.

MOTOR_DIRECTION = 1

def depth_to_motor_position(wedge_depth, zero_position, home_depth, reduction_ratio = 4):
    ## Motor position (turns) that puts the wedge at wedge_depth (mm below the water surface).
    ## zero_position is the motor position found by home(), where the wedge is at home_depth (mm).
    distance_above_home = home_depth - wedge_depth
    return zero_position + MOTOR_DIRECTION * linear_to_rotations(distance_above_home) * reduction_ratio

def wait_until(end_time):
    remaining = end_time - time.monotonic()
    if remaining > 0:
        time.sleep(remaining)

def stop_pressed(motor, stop_button):
    ## True (and the motor is set to idle) if stop_button is pressed
    if stop_button is not None and stop_button.check() == 1:
        motor.idleAxis()
        return True
    return False

def clamped_target(wedge_depth, zero_position, home_depth, reduction_ratio):
    ## Never ask for a point deeper than home (that is where the limit switches are)
    return depth_to_motor_position(min(wedge_depth, home_depth), zero_position, home_depth, reduction_ratio)

## Moves the wedge from where it is to target_depth (mm) at approach_speed (mm/s), then waits until it is there.
## Used right after homing to bring the wedge up to the starting depth.
## Returns True when it arrived, False if stop_button was pressed (the motor is set to idle)

def move_to_depth(motor, target_depth, zero_position, home_depth, reduction_ratio=4, filter_bandwidth=15, stream_hz=40, stop_button=None, approach_speed=20, settle_tolerance=0.02, settle_timeout=5):

    motor.position_filter_mode(filter_bandwidth)
    motor.closed_loop()

    target = clamped_target(target_depth, zero_position, home_depth, reduction_ratio)

    current_position = motor.feedback()[0]
    if current_position is None:
        current_position = zero_position         ## right after homing the wedge is at home

    distance = rotations_to_linear(abs(target - current_position) / reduction_ratio)   ## mm
    steps = max(1, int(distance / approach_speed * stream_hz))

    move_start = time.monotonic()
    for i in range(1, steps + 1):
        if stop_pressed(motor, stop_button):
            return False
        motor.stream_position(current_position + (target - current_position) * i / steps)
        wait_until(move_start + i / stream_hz)

    ## Wait until the wedge is actually there (or give up waiting after settle_timeout seconds)

    settle_end = time.monotonic() + settle_timeout
    while time.monotonic() < settle_end:
        if stop_pressed(motor, stop_button):
            return False
        position = motor.feedback()[0]
        if position is not None and abs(position - target) < settle_tolerance:
            break
        time.sleep(0.05)
    time.sleep(0.5)

    return True

## stroke_values in m (positive = deeper, as in the paper), time_values in s,
## starting_depth and home_depth in mm, zero_position in motor turns (from home()).
## 1. Makes sure the wedge is at starting_depth (quick if move_to_depth already put it there)
## 2. Plays the stroke profile, measured from starting_depth
## Returns True when the whole profile was played, False if stop_button was pressed (the motor is set to idle)

def follow_time_series(stroke_values, time_values, motor, zero_position, starting_depth, home_depth, reduction_ratio=4, filter_bandwidth=15, stream_hz=40, stop_button=None, approach_speed=20, settle_tolerance=0.02, settle_timeout=5):

    total_time = time_values[-1] - time_values[0]
    n_points = max(2, int(total_time * stream_hz))
    sample_times = np.linspace(time_values[0], time_values[-1], n_points)
    sample_strokes = np.interp(sample_times, time_values, stroke_values)

    ## 1. Move to (or confirm we are at) the starting depth

    if not move_to_depth(motor, starting_depth, zero_position, home_depth, reduction_ratio, filter_bandwidth,
                         stream_hz, stop_button, approach_speed, settle_tolerance, settle_timeout):
        return False

    ## 2. Play the profile (stroke is in m, depths in mm)

    profile_start = time.monotonic()
    for i in range(len(sample_times)):
        if stop_pressed(motor, stop_button):
            return False

        motor.stream_position(clamped_target(starting_depth + sample_strokes[i] * 1000, zero_position, home_depth, reduction_ratio))
        wait_until(profile_start + sample_times[i] - sample_times[0])

    return True
        

## Composite Time Series
'''
amplitude_list = [10, 5, 2, 3, 4, 6, 7, 7]
frequency_list = [2, 1, 1.5, 1.7, 2, 1.1, 0.5, 2.1]
phase_list = [0, 0, 0, 0, 0, 0, 0, 0]

composite_stroke = calculate_composite(amplitude_list, frequency_list, phase_list, 80, 25)[0]
composite_time = calculate_composite(amplitude_list, frequency_list, phase_list, 80, 25)[1]

plot_time_series(composite_stroke, composite_time)
'''


'''
if __name__ == "__main__":
    GPIO.setmode(GPIO.BCM)
    
    motor = objects.ODESC()
    
    motor.clear_errors()
    motor.set_position_mode()
    
    limit_switch_1 = objects.limit_switch(19)
    limit_switch_2 = objects.limit_switch(10)
    
    motor.closed_loop()
    
    zero_position = home(motor, limit_switch_1, limit_switch_2)
    
    motor.set_position(zero_position + 2.5)
    
    frequency = 1.5
    starting_depth = 30
    height = 30
    depth = 80
    
    height = calculate_max_amplitude_linear(frequency, starting_depth, height, depth)
    
    stroke_values = calculate_linear(frequency, starting_depth, height, depth, subdivisions = 500)[0]
    time_values = calculate_linear(frequency, starting_depth, height, depth, subdivisions = 500)[1]
    
    follow_time_series(stroke_values, time_values, motor, zero_position, 30, 80)
'''