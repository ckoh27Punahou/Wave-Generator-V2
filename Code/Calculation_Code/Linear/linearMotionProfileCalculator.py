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

## Iterative Dispersion Solver

def smooth(arr, w=25):
    return np.convolve(arr, np.ones(w)/w, mode='same')

def iterativeSolver(f, D):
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

## Change for different profiles

subdivisions = 1000000
stepLength = 0.001

f = 1
SD = 0.08
H = 0.04
D = 0.1

## DO NOT CHANGE THESE VARIABLES

L = iterativeSolver(f, D)
K = 2 * np.pi / L
A = 74 * (np.pi / 180)
T = np.sqrt((2 * np.pi * L) / (9.81 * np.tanh((2 * np.pi * D) / L)))
v = L/T
C = []

## Creating list of testable C's

for i in range(0, subdivisions + 1):
    C.append(i * stepLength)

x = []
y = []

## Create parametric array relating t and S through x sub c

for i in C:
    S = -SD + np.sqrt((SD ** 2) + (H * np.sin(K * i) / (K * np.tan(A))) + (H ** 2 * (np.cos(K * i) ** 2)) / 4)
    t = (i + np.tan(A) * (S + 0.5 * H * np.cos(K * i))) / v

    x.append(t)
    y.append(S)

Stroke = np.array(y)
time = np.array(x)

## Max Stroke Check

tipDepth = SD + Stroke

if np.isnan(tipDepth).any():
    print("Wedge comes out of water. Needs deeper starting depth.")

deepest = np.nanmax(tipDepth)          # deepest the tip ever gets
if deepest > D:
    print(f"Wedge hits bottom, reaches {deepest:.3f} m vs floor at {D} m.")
else:
    print(f"OK. Tip goes to {deepest:.3f} m, clearance {D - deepest:.3f} m above the floor.")

## Graphing Output

timeSpacing = np.linspace(time.min(), time.max(), subdivisions + 1)
order = np.argsort(time)
uniformTime = np.interp(timeSpacing, time[order], Stroke[order])

velocity = np.gradient(uniformTime, timeSpacing)
acceleration = np.gradient(velocity, timeSpacing)

classificationValue = K * D / np.pi
print("Classification Number:", classificationValue)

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
    ax.set_xlim(0, 4 * T)
    ax.grid(True)

fig.suptitle('Wedge Motion Profile')
fig.tight_layout()
plt.show()