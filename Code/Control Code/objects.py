#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from RPLCD.i2c import CharLCD
import RPi.GPIO as GPIO
import serial
import time

## Create Motor Class

class ODESC: 
    
    def __init__(self):
        self.ser = serial.Serial('/dev/serial0', 115200, timeout=1)
    
    ## Send line to ODESC
    
    def send(self,line):
        self.ser.write((line + '\n').encode())
        
    ## Read Parameter
    
    def read_parameter(self, name):
        self.send('r ' + name)                           ## Send Request to ODESC
        return self.ser.readline().decode().strip()     ## Return Recieved Reply
    
    ## Robust Read Parameter --- read_parameter() itself has a tendancy to fail on occasion
    
    def query(self, line, retries = 6):
        for i in range(retries):
            self.ser.reset_input_buffer()
            self.send(line)
            reply = self.ser.readline().decode(errors='replace').strip()
            if reply and 'unknown' not in reply.lower():
                return reply
            time.sleep(0.05)
        return None
    
    def closed_loop(self):
        self.send('w axis0.requested_state 8')
        
    def idleAxis(self):
        self.send('w axis0.requested_state 1')
        
    def set_velocity_mode(self):
        self.send('w axis0.controller.config.control_mode 2')
        self.send('w axis0.controller.config.input_mode 1')

    def set_position_mode(self):
        self.send('w axis0.controller.config.control_mode 3')
        self.send('w axis0.controller.config.input_mode 1')
        
    def set_position(self, position, velocity_ff = 1, acceleration_ff = 1):
        self.send('p 0 {0} {1} {2}'.format(position, velocity_ff, acceleration_ff))

    def set_velocity(self, velocity):
        self.send('v 0 {}'.format(velocity))
    
    def position_filter_mode(self, bandwidth=15):
        self.send('w axis0.controller.config.input_filter_bandwidth {}'.format(bandwidth))
        self.send('w axis0.controller.config.control_mode 3')
        self.send('w axis0.controller.config.input_mode 3')

    def stream_position(self, position):
        self.send('w axis0.controller.input_pos {}'.format(position))
        
    def feedback(self):
        reply = self.query('f 0')
        if reply:
            parts = reply.split()
            if len(parts) == 2:
                try:
                    return float(parts[0]), float(parts[1])
                except ValueError:
                    pass
        return (None, None)
    
    def clear_errors(self):
        for field in ('axis0.error', 'axis0.motor.error', 'axis0.encoder.error',
                      'axis0.controller.error', 'axis0.sensorless_estimator.error'):
            self.send('w ' + field + ' 0')
            time.sleep(0.03)
        
class momentary_push_button:
    
    ## Input Type = 1 --> N.O. + GND
    ## Input Type != 1 --> N.C. + GND
    
    def __init__(self, pin_number, input_type = 1):
        if input_type == 1:
            GPIO.setup(pin_number, GPIO.IN, pull_up_down = GPIO.PUD_UP)
            self.unpressedState = 1
        else:
            GPIO.setup(pin_number, GPIO.IN, pull_up_down = GPIO.PUD_DOWN)
            self.unpressedState = 0
            
        self.pinNumber = pin_number
        
    ## 1 = Pressed
    ## 0 = Unpressed
            
    def check(self):
        input_state = GPIO.input(self.pinNumber)
        
        if input_state != self.unpressedState:
            return 1
        else:
            return 0
            
class LCD:
    
    def __init__(self, expander = 'PCF8574', address = 0x27, rows = 4, columns = 20):
        self.lcd = CharLCD(expander, address)
        self.lcd.clear()
        self.columns = columns
        self.rows = rows
        
    def clear(self):
        self.lcd.clear()
        
    def write_line(self, row, text = ''):
        self.lcd.cursor_pos = (row, 0)
        self.lcd.write_string(text.ljust(self.columns)[:self.columns])
        
    def write_LCD(self, text1, text2, text3, text4):
        self.lcd.cursor_pos = (0, 0)
        self.lcd.write_string(text1.ljust(self.columns)[:self.columns])
        self.lcd.cursor_pos = (1,0)
        self.lcd.write_string(text2.ljust(self.columns)[:self.columns])
        self.lcd.cursor_pos = (2, 0)
        self.lcd.write_string(text3.ljust(self.columns)[:self.columns])
        self.lcd.cursor_pos = (3,0)
        self.lcd.write_string(text4.ljust(self.columns)[:self.columns])
        
    def move_cursor(self, row, column):
        self.lcd.cursor_pos = (row, column)
        
    def write(self, text):
        self.lcd.write_string(text)
        
class keypad:
    
    def __init__(self, L1=5, L2=6, L3=13, L4=26, C1=4, C2=17, C3=27, C4=22):
        GPIO.setup(L1, GPIO.OUT)
        GPIO.setup(L2, GPIO.OUT)
        GPIO.setup(L3, GPIO.OUT)
        GPIO.setup(L4, GPIO.OUT)
        
        GPIO.setup(C1, GPIO.IN, pull_up_down=GPIO.PUD_DOWN)
        GPIO.setup(C2, GPIO.IN, pull_up_down=GPIO.PUD_DOWN)
        GPIO.setup(C3, GPIO.IN, pull_up_down=GPIO.PUD_DOWN)
        GPIO.setup(C4, GPIO.IN, pull_up_down=GPIO.PUD_DOWN)
        
        self.L1 = L1
        self.L2 = L2
        self.L3 = L3
        self.L4 = L4
        
        self.C1 = C1
        self.C2 = C2
        self.C3 = C3
        self.C4 = C4
        
    def check_line(self, line, characters):
        GPIO.output(line, GPIO.HIGH)
        if GPIO.input(self.C1) == 1:
            GPIO.output(line, GPIO.LOW)
            return(characters[0])
        if GPIO.input(self.C2) == 1:
            GPIO.output(line, GPIO.LOW)
            return(characters[1])
        if GPIO.input(self.C3) == 1:
            GPIO.output(line, GPIO.LOW)
            return(characters[2])
        if GPIO.input(self.C4) == 1:
            GPIO.output(line, GPIO.LOW)
            return(characters[3])
        
        GPIO.output(line, GPIO.LOW)
        return 0
        
    def check_keypad(self):
        row1 = self.check_line(self.L1, ['1', '2', '3', 'A'])
        row2 = self.check_line(self.L2, ['4','5','6','B'])
        row3 = self.check_line(self.L3, ['7','8','9','C'])
        row4 = self.check_line(self.L4, ['*','0','#','D'])
        
        if row1 != 0:
            return row1
        if row2 != 0:
            return row2
        if row3 != 0:
            return row3
        if row4 != 0:
            return row4
        else:
            return None
        
class limit_switch:
    
    def __init__(self, pin):
        GPIO.setup(pin, GPIO.IN, pull_up_down=GPIO.PUD_UP)
        
        self.input_pin = pin
        
    def check_switch(self):
        if GPIO.input(self.input_pin) == 0:
            return 1
        else:
            return 0
        
if __name__ == '__main__':
    print("Test Run")
    
    GPIO.setmode(GPIO.BCM)
    
    try:
        
        end_time = time.time() + 30
        
        limit_switch_1 = limit_switch(19)
        limit_switch_2 = limit_switch(10)
        start_button = momentary_push_button(23)
        stop_button = momentary_push_button(24)
        motor = ODESC()
        keypad = keypad()
        screen = LCD()  
        motor.set_position(0)
        
        motor_status = 0
        
        while time.time() < end_time:
            
            limit_switch_input = limit_switch_1.check_switch()
            limit_switch_2_input = limit_switch_2.check_switch()
            keypad_input = keypad.check_keypad()
            
            start_button_input = start_button.check()
            stop_button_input = stop_button.check()
            
            ## 0 == Off
            ## 1 == On
            
            if motor_status == 0 and start_button_input:
                motor_status = 1
                motor.closed_loop()
                
            if motor_status == 1 and stop_button_input:
                motor_status = 0
                motor.idleAxis()
            
            if limit_switch_input == 1:
                print('Limit Switch Pressed')
                screen.write_line(1, 'Limit Switch Pressed')
            if limit_switch_2_input == 1:
                print('Limit Switch 2 Pressed')
                screen.write_line(2, 'Limit Switch 2 Pressed')
            else:
                screen.write_line(1, 'Limit Switch Unpressed')
                screen.write_line(2, 'Limit Switch 2 Unpressed')

            if keypad_input != None and motor_status == 1:
                print('Keypad Pressed: ' + str(keypad_input))
                try:
                    motor.set_velocity(int(keypad_input))
                    screen.write_line(0, 'Moving to Position (RPM) ' + str(keypad_input))
                except:
                    screen.write_line(0, 'Invalid Input')
            elif keypad_input != 0:
                print('Motor Not Enabled')
            else:
                screen.write_line(0, 'Keypad Unpressed')
                
            if stop_button_input == 1:
                motor.idleAxis()
                
        screen.clear()
        screen.write_line(0, "Self-test OK")
    
    finally:
        GPIO.cleanup()