#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Mon Jul 27 17:17:37 2026

@author: charliekoh

Control panel (20x4 LCD + 4x4 keypad + start/stop buttons).

One call to run_cycle() is one full wave:
    choose wave type -> enter settings -> calculate motion profile -> confirm
    -> home -> make the wave -> "Wave complete" -> press Start for another wave

firmware_build_v1.py calls run_cycle() forever, so the user can keep making waves.

Keypad while typing a number:
    0-9   digits
    *     decimal point
    #     delete last character
    Start button  accept (an empty entry keeps the last value used, if there is one)
    Stop button   clear the entry
"""

import warnings
import time

import numpy as np

import backend_functions as backend

POLL_DELAY = 0.02           ## seconds between input checks
MESSAGE_DELAY = 2           ## seconds an information screen stays up

MAX_PERIODS = 100

## Values entered last time, offered as defaults the next time round

last_values = {}

## ---------------------------------------------------------------- Basic input

def wait_for_key_release(keypad):
    while keypad.check_keypad() is not None:
        time.sleep(POLL_DELAY)

def wait_for_button_release(button):
    while button.check() == 1:
        time.sleep(POLL_DELAY)

def wait_for_start_or_stop(start_button, stop_button):
    ## Returns 'start' or 'stop', whichever is pressed first (after both are released)
    wait_for_button_release(start_button)
    wait_for_button_release(stop_button)

    while True:
        if start_button.check() == 1:
            wait_for_button_release(start_button)
            return 'start'
        if stop_button.check() == 1:
            wait_for_button_release(stop_button)
            return 'stop'
        time.sleep(POLL_DELAY)

def wait_for_start(start_button):
    wait_for_button_release(start_button)
    while start_button.check() == 0:
        time.sleep(POLL_DELAY)
    wait_for_button_release(start_button)

def show_message(screen, line_1 = '', line_2 = '', line_3 = '', line_4 = '', delay = MESSAGE_DELAY):
    screen.clear()
    screen.write_LCD(line_1, line_2, line_3, line_4)
    if delay:
        time.sleep(delay)

def format_number(value):
    ## 20.0 -> '20', 1.25 -> '1.25'
    return ('%.2f' % value).rstrip('0').rstrip('.')

def keypad_LCD_input(keypad, screen, start_button, stop_button, prompt, unit = '',
                     integer = False, minimum = None, maximum = None, key = None):
    ## Asks for one number on the keypad and returns it (int if integer = True, otherwise float).
    ## key: name used to remember the value for next time

    default = last_values.get(key) if key else None
    entry = ''

    help_line = 'Start=OK Stop=clear'
    if default is not None:
        hint = 'Last: ' + format_number(default) + ' ' + unit
    elif integer:
        hint = '#=delete'
    else:
        hint = '*=.  #=delete'

    def redraw():
        screen.write_LCD(prompt, '> ' + entry + ('_' if len(entry) < 15 else ''), hint, help_line)

    screen.clear()
    redraw()

    wait_for_button_release(start_button)
    wait_for_button_release(stop_button)
    wait_for_key_release(keypad)

    while True:
        key_pressed = keypad.check_keypad()

        if key_pressed is not None:
            if key_pressed.isdigit() and len(entry) < 8:
                entry += key_pressed
            elif key_pressed == '*' and not integer and '.' not in entry and len(entry) < 8:
                entry += '.' if entry else '0.'
            elif key_pressed == '#':
                entry = entry[:-1]
            redraw()
            wait_for_key_release(keypad)

        if stop_button.check() == 1:
            entry = ''
            redraw()
            wait_for_button_release(stop_button)

        if start_button.check() == 1:
            wait_for_button_release(start_button)

            if entry == '' and default is not None:
                value = default
            else:
                try:
                    value = int(entry) if integer else float(entry)
                except ValueError:
                    value = None

            if value is None:
                error = 'Enter a number'
            elif minimum is not None and value < minimum:
                error = 'Minimum is ' + format_number(minimum)
            elif maximum is not None and value > maximum:
                error = 'Maximum is ' + format_number(maximum)
            else:
                if key:
                    last_values[key] = value
                return value

            show_message(screen, 'Invalid entry', error, '', 'Try again')
            entry = ''
            screen.clear()
            redraw()

        time.sleep(POLL_DELAY)

def multiple_choice_keypad(keypad, screen, options):
    ## Shows up to 4 options as A) B) C) D) and returns the index of the one picked

    letters = ['A', 'B', 'C', 'D']
    lines = [letters[i] + ') ' + str(options[i]) if i < len(options) else '' for i in range(4)]

    screen.clear()
    screen.write_LCD(*lines)

    wait_for_key_release(keypad)

    while True:
        key_pressed = keypad.check_keypad()
        if key_pressed in letters[:len(options)]:
            wait_for_key_release(keypad)
            return letters.index(key_pressed)
        time.sleep(POLL_DELAY)

## ---------------------------------------------------------------- Settings screens

WAVE_TYPES = ['Linear', 'Soliton', 'Irregular']

def input_depths(keypad, screen, start_button, stop_button):
    depth = keypad_LCD_input(keypad, screen, start_button, stop_button,
                             'Water depth (mm):', 'mm', minimum = 1, key = 'depth')
    starting_depth = keypad_LCD_input(keypad, screen, start_button, stop_button,
                                      'Starting depth (mm):', 'mm', minimum = 1,
                                      maximum = depth, key = 'starting_depth')
    return depth, starting_depth

def user_input(keypad, start_button, stop_button, screen):
    ## Returns a dictionary with 'type' and that wave's settings

    show_message(screen, 'Select wave type', 'with keys A to C', '', '', delay = 1.5)
    wave_type = WAVE_TYPES[multiple_choice_keypad(keypad, screen, WAVE_TYPES)]

    show_message(screen, 'Wave type:', wave_type, '', '', delay = 1)

    settings = {'type': wave_type}

    if wave_type == 'Linear':
        settings['height'] = keypad_LCD_input(keypad, screen, start_button, stop_button,
                                              'Wave height (mm):', 'mm', minimum = 0.1, key = 'linear_height')
        settings['frequency'] = keypad_LCD_input(keypad, screen, start_button, stop_button,
                                                 'Frequency (Hz):', 'Hz', minimum = 0.1, maximum = 5, key = 'linear_frequency')
        settings['periods'] = keypad_LCD_input(keypad, screen, start_button, stop_button,
                                               'Number of periods:', '', integer = True,
                                               minimum = 1, maximum = MAX_PERIODS, key = 'linear_periods')

    elif wave_type == 'Soliton':
        settings['height'] = keypad_LCD_input(keypad, screen, start_button, stop_button,
                                              'Wave height (mm):', 'mm', minimum = 0.1, key = 'soliton_height')

    elif wave_type == 'Irregular':
        show_message(screen, 'Select a preset', 'with keys A to D', '', '', delay = 1.5)
        preset_names = [preset['name'] for preset in backend.irregular_presets]
        settings['preset'] = backend.irregular_presets[multiple_choice_keypad(keypad, screen, preset_names)]

        show_message(screen, 'Preset:', settings['preset']['name'],
                     'Periods count the', 'largest wave', delay = 2)
        settings['periods'] = keypad_LCD_input(keypad, screen, start_button, stop_button,
                                               'Number of periods:', '', integer = True,
                                               minimum = 1, maximum = MAX_PERIODS, key = 'irregular_periods')

    settings['depth'], settings['starting_depth'] = input_depths(keypad, screen, start_button, stop_button)

    return settings

## ---------------------------------------------------------------- Motion profiles

def calculate_profile(settings, angle = backend.wedge_angle, subdivisions = 500):
    ## Returns (stroke_series, time_series, notes, error)
    ## notes: lines to show the user (e.g. the height was limited); error: None or a reason string

    depth = settings['depth']
    starting_depth = settings['starting_depth']
    notes = []

    if starting_depth >= depth:
        return None, None, notes, 'Start depth >= depth'

    if settings['type'] == 'Linear':
        height = backend.calculate_max_amplitude_linear(settings['frequency'], starting_depth, settings['height'], depth)
        if height is None:
            return None, None, notes, 'Wedge cannot make it'
        if height < settings['height']:
            notes = ['Height limited to', format_number(height) + ' mm']
        settings['used_height'] = height

        time_length = settings['periods'] / settings['frequency']
        stroke, times = backend.calculate_linear(settings['frequency'], starting_depth, height, depth,
                                                 time_length, angle, subdivisions)

    elif settings['type'] == 'Soliton':
        height = backend.calculate_max_amplitude_soliton(starting_depth, settings['height'], depth, angle)
        if height is None:
            return None, None, notes, 'Wedge cannot make it'
        if height < settings['height']:
            notes = ['Height limited to', format_number(height) + ' mm']
        settings['used_height'] = height

        stroke, times = backend.calculate_soliton(starting_depth, height, depth, angle, subdivisions = subdivisions)

    elif settings['type'] == 'Irregular':
        preset = settings['preset']
        time_period = settings['periods'] * backend.irregular_period(preset)

        ## Keep the point density the same however many periods are asked for
        points = max(subdivisions, int(200 * time_period))

        with warnings.catch_warnings(record = True) as caught:
            warnings.simplefilter('always')
            result = backend.calculate_composite(preset['heights'], preset['frequencies'], preset['phases'],
                                                 depth, starting_depth, angle, time_period, points)
        if result is None or caught:
            return None, None, notes, 'Wedge cannot make it'
        stroke, times = result

    else:
        return None, None, notes, 'Unknown wave type'

    if np.any(np.isnan(stroke)) or not backend.depth_check(stroke, starting_depth, depth):
        return None, None, notes, 'Outside depth limits'

    return stroke, times, notes, None

def settings_summary(settings):
    ## Shows the height actually used, which can be lower than the one entered
    height = settings.get('used_height', settings.get('height', 0))
    if settings['type'] == 'Linear':
        return 'H ' + format_number(height) + 'mm f ' + format_number(settings['frequency']) + 'Hz'
    if settings['type'] == 'Soliton':
        return 'H ' + format_number(height) + ' mm'
    if settings['type'] == 'Irregular':
        return settings['preset']['name']
    return ''

def make_wave(motor, screen, start_button, stop_button, limit_switch_1, limit_switch_2, settings):
    ## Calculates, confirms, homes and runs one wave. Returns a message for the "finished" screen.

    show_message(screen, 'Calculating motion', 'profile...', 'Please wait', '', delay = 0)

    stroke_series, time_series, notes, error = calculate_profile(settings)

    if error is not None:
        show_message(screen, 'Invalid settings', error, '', 'Start = continue', delay = 0)
        wait_for_start(start_button)
        return None

    duration = time_series[-1] - time_series[0]

    show_message(screen, 'Calculation complete', *(notes + ['', ''])[:2], '', delay = MESSAGE_DELAY if notes else 1)

    ## Confirm before anything moves

    periods_text = (str(settings['periods']) + ' periods, ') if 'periods' in settings else ''
    screen.clear()
    screen.write_LCD('Ready: ' + settings['type'],
                     settings_summary(settings),
                     periods_text + format_number(duration) + ' s',
                     'Start=go Stop=cancel')

    if wait_for_start_or_stop(start_button, stop_button) == 'stop':
        return 'Cancelled'

    show_message(screen, 'Homing...', 'Please wait', '', '', delay = 0)
    zero_position = backend.home(motor, limit_switch_1, limit_switch_2)

    ## Bring the wedge up to the starting depth and hold it there

    show_message(screen, 'Homing complete', 'Moving to starting', 'depth...', 'Stop = abort', delay = 0)

    if not backend.move_to_depth(motor, settings['starting_depth'], zero_position, settings['depth'], 4,
                                 stop_button = stop_button):
        wait_for_button_release(stop_button)
        return 'Stopped by user'

    ## Wait here as long as needed (e.g. for the water to settle) before making the wave

    screen.clear()
    screen.write_LCD('At starting depth', format_number(settings['starting_depth']) + ' mm',
                     'Start = make wave', 'Stop = cancel')

    if wait_for_start_or_stop(start_button, stop_button) == 'stop':
        return 'Cancelled'

    show_message(screen, 'Making waves...', settings['type'], 'Time ' + format_number(duration) + ' s', 'Stop = abort', delay = 0)

    finished = backend.follow_time_series(stroke_series, time_series, motor, zero_position,
                                          settings['starting_depth'], settings['depth'], 4,
                                          stop_button = stop_button)

    if not finished:
        wait_for_button_release(stop_button)
        return 'Stopped by user'

    return 'Wave complete!'

## ---------------------------------------------------------------- One full cycle

def run_cycle(motor, screen, start_button, stop_button, limit_switch_1, limit_switch_2, keypad):

    settings = user_input(keypad, start_button, stop_button, screen)

    result = make_wave(motor, screen, start_button, stop_button, limit_switch_1, limit_switch_2, settings)

    if result is None:
        ## Invalid settings: the user already saw why, go straight back to the start
        return

    screen.clear()
    screen.write_LCD(result, '', 'Press Start to make', 'another wave')
    wait_for_start(start_button)
