#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Tue Jul 28 12:44:40 2026

@author: charliekoh
"""

import objects
import backend_functions
import RPi.GPIO as GPIO
import frontend_functions as frontend

import numpy as np
import time
import serial

## Basic Startup Sequence

## Object Declarations

GPIO.setmode(GPIO.BCM)

motor = objects.ODESC()

start_button = objects.momentary_push_button(23)
stop_button = objects.momentary_push_button(24)

home_button = objects.momentary_push_button(12)

limit_switch_1 = objects.limit_switch(10)
limit_switch_2 = objects.limit_switch(19)

screen = objects.LCD()

keypad = objects.keypad()

## Undecided UI Features

input_button_2 = objects.momentary_push_button(16)
input_button_3 = objects.momentary_push_button(20)

## Boot Sequence

screen.clear()
screen.write_LCD('Booting', 'Wave Generator v2.2', 'Charlie Koh', 'HMEC')
time.sleep(5)

## Main loop: one wave per cycle, forever.
## If anything goes wrong in a cycle, the motor is set to idle, the error is shown,
## and the next cycle starts once Start is pressed.

try:
    while True:

        motor.clear_errors()

        try:
            frontend.run_cycle(motor, screen, start_button, stop_button, limit_switch_1, limit_switch_2, keypad)

        except KeyboardInterrupt:
            raise

        except Exception as error:
            motor.idleAxis()
            print('Cycle failed:', repr(error))

            screen.clear()
            screen.write_LCD('Error - motor idle', type(error).__name__, str(error)[:20], 'Start = continue')
            frontend.wait_for_start(start_button)

finally:
    motor.idleAxis()
    screen.clear()
    GPIO.cleanup()
