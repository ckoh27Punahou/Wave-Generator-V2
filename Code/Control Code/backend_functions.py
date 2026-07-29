#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import numpy as np
# import RPi.GPIO as GPIO
import matplotlib.pyplot as plt

import time
# import objects

wedge_angle = 70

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
    
    motor.set_velocity_mode()
    
    motor.set_velocity(-2.5)
    
    while limit_switch_1_input == 0 and limit_switch_2_input == 0:
        limit_switch_1_input = limit_switch_1.check_switch()
        limit_switch_2_input = limit_switch_2.check_switch()
    
    motor.set_velocity(0)    
    zero_position_1 = motor.feedback()[0]
    
    motor.set_position_mode()
    motor.set_position(zero_position_1 + 1, 0.5)
    
    time.sleep(1)
    
    motor.set_velocity_mode()
    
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
    
    step_length = 1 / (frequency * subdivisions)
    
    L = iterative_solver(frequency, depth)
    K = 2 * np.pi / L
    T = 1/frequency
    v = L/T
    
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
    
    repeated_stroke_values = stroke_values
    repeated_time_values = time_values
    
    repeats = round(time_length / T)
    
    for i in range(1, repeats):
        repeated_stroke_values = np.append(repeated_stroke_values, stroke_values)
        repeated_time_values = np.append(repeated_time_values, time_values + T * i)
        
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
    
    angle = angle * np.pi / 180
    depth = depth / 1000
    starting_depth = starting_depth / 1000
    
    amplitude_list = np.array(amplitude_list) / 1000
    
    step_length = time_period / subdivisions
    
    C = []
    
    S = []
    t = []
    
    if len(amplitude_list) == len(frequency_list) == len(phase_list):
        
        for i in range(0, subdivisions + 1): 
            C.append(i * step_length)
            
        ## Calculates the "reference" wave velocity used in equation 28
            
        peak_index = int(np.argmax(amplitude_list))
        wavelength_reference = iterative_solver(frequency_list[peak_index], depth)
        reference_wave_velocity = wavelength_reference * frequency_list[peak_index]  
            
        for x in C:

            quantity_1 = 0
            quantity_2 = 0
            quantity_3 = 0
        
            for i in range(len(amplitude_list)):
                wavelength = iterative_solver(frequency_list[i], depth)
                
                wave_number = 2 * np.pi / wavelength
                
                ## Stroke Calculations
                
                quantity_1 += amplitude_list[i] / wave_number * np.sin(wave_number * x + phase_list[i])
                quantity_2 += amplitude_list[i] * np.cos(wave_number * x + phase_list[i])
                
                ## Time Calculations
                
                quantity_3 += amplitude_list[i] * np.cos(wave_number * x + phase_list[i])
                
            square_root_value = 2/np.tan(angle) * quantity_1 + quantity_2 ** 2 + starting_depth ** 2
            
            stroke_value = -starting_depth + np.sqrt(square_root_value)
            time_value = x/reference_wave_velocity + np.tan(angle) / reference_wave_velocity * (stroke_value + quantity_3)
            
            S.append(stroke_value)
            t.append(time_value)
            
        return S, t
        
    else:
        ## Invalid Input
        
        return None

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
    
    while (quantity_1 > quantity_2 or depth_check(stroke_values, starting_depth, depth) == False) and height >= 0:
        
         height -= 1 / 10000
         
         quantity_1 = height ** 2 / 2
         quantity_2 = starting_depth ** 2
         stroke_values = calculate_linear(frequency, starting_depth, height, depth, subdivisions = subdivisions)[0]
             
    return height

def calculate_max_amplitude_soliton(starting_depth, height, depth, angle = wedge_angle, subdivisions = 10000):
    angle = angle * np.pi / 180
    
    quantity_1 = 8 * depth / (depth ** 2 - starting_depth ** 2) * np.sqrt(height * depth / 3)
    quantity_2 = np.tan(angle)
    quantity_3 = 1.5 * np.sqrt(depth / height) ** 3
    
    stroke_values = calculate_soliton(starting_depth, height, depth, angle)[0]
    
    if quantity_1 < quantity_2 < quantity_3 and depth_check(stroke_values, starting_depth, depth):
        return height
    
    while (quantity_1 > quantity_2 or quantity_3 < quantity_2 or depth_check(stroke_values, starting_depth, depth) == False) and height >= 0:
        height -= 1 / 10000
        
        quantity_1 = 8 * depth / (depth ** 2 - starting_depth ** 2) * np.sqrt(height * depth / 3)
        quantity_3 = 1.5 * np.sqrt(depth / height) ** 3
        
        stroke_values = calculate_soliton(starting_depth, height, depth, angle)[0]
            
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
    
def follow_time_series(stroke_values, time_values, motor, zero_position, starting_depth, home_depth, reduction_ratio, filter_bandwidth=15, stream_hz=40):

    total_time = time_values[-1] - time_values[0]
    n_points = max(2, int(total_time * stream_hz))
    sample_times = np.linspace(time_values[0], time_values[-1], n_points)
    sample_strokes = np.interp(sample_times, time_values, stroke_values)

    motor.position_filter_mode(filter_bandwidth)
    motor.closed_loop()

    motor_starting_depth = linear_to_rotations(home_depth - starting_depth)
    motor.stream_position(motor_starting_depth)
    time.sleep(1)                      # let it settle at the start point

    previous_time = sample_times[0]
    for i in range(len(sample_times)):
        target = motor_starting_depth + linear_to_rotations(sample_strokes[i] * reduction_ratio * 1000)
        motor.stream_position(target)
        dt = sample_times[i] - previous_time
        if dt > 0:
            time.sleep(dt)
        previous_time = sample_times[i]
        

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