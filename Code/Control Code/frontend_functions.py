#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Mon Jul 27 17:17:37 2026

@author: charliekoh
"""

import numpy as np
import RPi.GPIO as GPIO
import matplotlib.pyplot as plt

import backend_functions as backend

import time
import objects

def keypad_LCD_input(keypad, screen, exit_button, clear_button, row = 1, column = 0, time_delay = 0.1):
    
    exit_input = 0
    clear_input = 0
    
    output_string = ''
        
    while exit_input == 0:
        
        clear_input = 0
        
        keypad_input = keypad.check_keypad()
        clear_button_input = clear_button.check()
        exit_button_input = exit_button.check()
        
        screen.move_cursor(row, column)
        screen.write(output_string)
        
        if clear_button_input == 1:
            clear_input = 1
            
        if exit_button_input == 1:
            exit_input = 1
            break
            
        if keypad_input != None:
            output_string += str(keypad_input)
            
            screen.move_cursor(row, column)
            screen.write(output_string)
            
            time.sleep(time_delay)
        
        if clear_input == 1:
            screen.move_cursor(row, column)
            screen.write('                        ')
            output_string = ''

    
    return output_string

def multiple_choice_keypad(keypad, screen, option_1, option_2, option_3, option_4):
    
    screen.write_line(0, 'Select one option')
    screen.write_line(1, 'by selecting key')
    time.sleep(5)
    
    screen.clear()
    
    line_1 = 'A) ' + str(option_1)
    line_2 = 'B) ' + str(option_2)
    line_3 = 'C) ' + str(option_3)
    line_4 = 'D) ' + str(option_4)
    
    screen.write_LCD(line_1, line_2, line_3, line_4)
    
    while True:
        
        keypad_input = keypad.check_keypad()
        
        if keypad_input == 'A':
            return option_1
        if keypad_input == 'B':
            return option_2
        if keypad_input == 'C':
            return option_3
        if keypad_input == 'D':
            return option_4
        
def user_input(keypad, start_button, stop_button, screen):
    
    screen.clear()
    screen.write_LCD('Please input settings', 'Start button = yes', 'Stop button = clear', 'Units are mm and hz')
    time.sleep(5)
    
    ## Wave Type Selection
    
    screen.clear()
    screen.write_line(0, 'Please Select Wave Type')
    time.sleep(3)
    
    wave_type = multiple_choice_keypad(keypad, screen, 'Soliton', 'Linear', 'Stokes', 'Irregular')
    
    screen.clear()
    screen.write_line(0, 'Selected Wave Type: ')
    screen.write_line(1, str(wave_type))
    
    screen.clear()
    
    ## Linear
    
    if wave_type == 'Linear':
    
        screen.write_line(0, 'Selected Amplitude: ')
        amplitude = float(keypad_LCD_input(keypad, screen, start_button, stop_button))
        time.sleep(3)
        
        screen.clear()
        screen.write_line(0, 'Selected Frequency: ')
        frequency = float(keypad_LCD_input(keypad, screen, start_button, stop_button))
        time.sleep(3)
        
        screen.clear()
        screen.write_line(0, 'Starting Depth: ')
        starting_depth = float(keypad_LCD_input(keypad, screen, start_button, stop_button))
        time.sleep(3)
        
        screen.clear()
        screen.write_line(0, 'Depth: ')
        depth = float(keypad_LCD_input(keypad, screen, start_button, stop_button))
        time.sleep(3)
        
        return wave_type, frequency, starting_depth, amplitude, depth
        
    
    ## Soliton
    
    if wave_type == 'Soliton':
        
        screen.write_line(0, 'Selected Amplitude: ')
        amplitude = float(keypad_LCD_input(keypad, screen, start_button, stop_button))
        time.sleep(3)
                
        screen.clear()
        screen.write_line(0, 'Starting Depth: ')
        starting_depth = float(keypad_LCD_input(keypad, screen, start_button, stop_button))
        time.sleep(3)
        
        screen.clear()
        screen.write_line(0, 'Depth: ')
        depth = float(keypad_LCD_input(keypad, screen, start_button, stop_button))
        time.sleep(3)
        
        return wave_type, starting_depth, amplitude, depth
        
    ## Stokes
    
    if wave_type == 'Stokes':
        
        screen.write_line(0, 'Please select a profile')
        time.sleep(3)
        
        screen.clear()
        profile_selection = multiple_choice_keypad(keypad, screen, 'Profile 1', 'Profile 2', 'Profile 3', 'Profile 4')
        
        return wave_type, profile_selection
    
    ## Irregular
    
    if wave_type == 'Irregular':
        
        screen.write_line(0, 'Please select a profile')
        time.sleep(3)
        
        screen.clear()
        profile_selection = multiple_choice_keypad(keypad, screen, 'Profile 1', 'Profile 2', 'Profile 3', 'Profile 4')
        
        return wave_type, profile_selection
    
## Inputs are in mm

def execute_linear(motor, screen, start_button, stop_button, limit_switch_1, limit_switch_2, frequency, starting_depth, height, depth, time_length = 10, angle = backend.wedge_angle, subdivisions = 500):
    
    screen.clear()
    screen.write_line(0, 'Homing...')
    screen.write_line(1, 'Please Wait')
    
    zero_position = backend.home(motor, limit_switch_1, limit_switch_2)
    
    screen.clear()
    screen.write_line(0, 'Homing Complete!')
    time.sleep(3)
    
    screen.clear()
    screen.write_line(0, 'Calculating Motion')
    screen.write_line(1, 'Profile')
    screen.write_line(2, 'Please Wait')
    
    height = backend.calculate_max_amplitude_linear(frequency, starting_depth, height, depth)
    
    if height == None:
        screen.clear()
        screen.write_line(0, 'Invalid Settings')
        return None
    
    stroke_series, time_series = backend.calculate_linear(frequency, starting_depth, height, depth, time_length, angle, subdivisions)
    
    screen.clear()
    screen.write_line(0, 'Calculations Complete!')
    time.sleep(3)
    screen.clear()
    screen.write_line(0, 'Making Waves')
    
    backend.follow_time_series(stroke_series, time_series, motor, zero_position, starting_depth, depth, 4)
    
    screen.clear()
    screen.write_line(0, 'Demonstration Done')
    time.sleep(3)
    screen.clear()
    
def execute_soliton(motor, screen, start_button, stop_button, limit_switch_1, limit_switch_2, starting_depth, height, depth, time_length = 10, angle = backend.wedge_angle, subdivisions = 500):
    
    screen.clear()
    screen.write_line(0, 'Homing...')
    screen.write_line(1, 'Please Wait')
    
    zero_position = backend.home(motor, limit_switch_1, limit_switch_2)
    
    screen.clear()
    screen.write_line(0, 'Homing Complete!')
    time.sleep(3)
    
    screen.clear()
    screen.write_line(0, 'Calculating Motion')
    screen.write_line(1, 'Profile')
    screen.write_line(2, 'Please Wait')
    
    height = backend.calculate_max_amplitude_soliton(starting_depth, height, depth)
    
    stroke_series, time_series = backend.calculate_soliton(starting_depth, height, depth, angle, time_length, subdivisions)
    
    screen.clear()
    screen.write_line(0, 'Calculations Complete!')
    time.sleep(3)
    screen.clear()
    screen.write_line(0, 'Making Soliton')
    
    backend.follow_time_series(stroke_series, time_series, motor, zero_position, starting_depth, depth, 4)
    
    screen.clear()
    screen.write_line(0, 'Demonstration Done')
    time.sleep(3)
    screen.clear()

## Need to write the front-end code for stokes and irregular waves. backend.calculate_composite(features) can generate a profile using the speed of the wave with largest amplitude

def execute_stokes(screen):
    screen.clear()
    screen.write_line(0, 'Feature Unavailable')
    time.sleep(5)
    
def execute_irregular(screen):
    screen.clear()
    screen.write_line(0, 'Feature Unavailable')
    time.sleep(5)
    
def run_cycle(motor, screen, start_button, stop_button, limit_switch_1, limit_switch_2, keypad):
    
    wave_inputs = user_input(keypad, start_button, stop_button, screen)
    
    if wave_inputs[0] == 'Linear':
        execute_linear(motor, screen, start_button, stop_button, limit_switch_1, limit_switch_2, wave_inputs[1], wave_inputs[2], wave_inputs[3], wave_inputs[4])
        
    if wave_inputs[0] == 'Soliton':
        execute_soliton(motor, screen, start_button, stop_button, limit_switch_1, limit_switch_2, wave_inputs[1], wave_inputs[2], wave_inputs[3])
        
    if wave_inputs[0] == 'Stokes':
        execute_stokes(screen)
        
    if wave_inputs[0] == 'Irregular':
        execute_irregular(screen)