import numpy as np
import matplotlib.pyplot as plt

## Variables

## Starting Depth = SD
## Wave Height = H
## Depth = D
## Wavelength = L
## Wave Number = K
## Wedge Angle = A
## Wave Speed = v
## T = Period

## Stroke Length = S
## X sub c = C
## t = time

## Smoothing function for velocity and acceleration graphs

def smooth(arr, w=25):
    return np.convolve(arr, np.ones(w)/w, mode='same')

## Change for different profiles

time_period = 10
subdivisions = 1000000
stepLength = time_period / subdivisions

SD = 0.03
H = 0.02
D = 0.08

## DO NOT CHANGE THESE VARIABLES

L = 2 * np.arctanh(0.99)
K = np.sqrt(3 * H / (4 * D ** 3))
v = np.sqrt(9.81 * (D + H))
A = 70 * (np.pi / 180)

C = []

x = []
y = []

## Creating list of testable C's

for i in range(0, subdivisions + 1): 
    C.append(i * stepLength)

## Create parametric array relating time and stroke length for each C

for i in C:

    S = -SD + np.sqrt(SD ** 2 + (4 * H / (np.tan(A) * K)) * (1 / (np.power(np.e, -2 * np.pi) + 1) - 1 / (np.power(np.e, 2 * K * i - 2 * np.pi) + 1)) + (H ** 2) * np.power(1/(np.cosh(K * i - np.pi)), 4))
    t = (np.tan(A) * (S + H / (np.cosh(K * i - np.pi))) + i) / v

    x.append(t)
    y.append(S)

Stroke = np.array(y)
time = np.array(x)

## Graphing Output

timeSpacing = np.linspace(time.min(), time.max(), subdivisions + 1)
order = np.argsort(time)
uniformTime = np.interp(timeSpacing, time[order], Stroke[order])

velocity = np.gradient(uniformTime, timeSpacing)
acceleration = np.gradient(velocity, timeSpacing)

fig, axes = plt.subplots(1, 3, figsize=(15, 4))  

axes[0].plot(timeSpacing, uniformTime)
axes[0].set_title('Position')
axes[0].set_ylabel('Stroke (m)')

axes[1].plot(timeSpacing, smooth(velocity))
axes[1].set_title('Velocity')
axes[1].set_ylabel('Velocity (m/s)')

axes[2].plot(timeSpacing, smooth(acceleration))
axes[2].set_title('Acceleration')
axes[2].set_ylabel('Acceleration (m/s²)')

for ax in axes:
    ax.set_xlabel('Time (s)')
    ax.set_xlim(0, 4)
    ax.grid(True)

fig.suptitle('Wedge Motion Profile')
fig.tight_layout()
plt.show()