import numpy as np
import matplotlib.pyplot as plt

## Column Notation: ([[1], [2], [3], [4], [5], [6], [7], [8], [9], [10]])
## Row Notation: ([[1, 2, 3, 4, 5, 6, 7, 8, 9, 10]])

## Contour Notation: (x-label, y-label, z-value, z-value mark level, colors, linewidths)

## Line Notation: (x-label, y-label, color, linestyle, linewidth)
## Color Map Notation: (z-value, colormap, origin, extent) -- origin should ALWAYS be 'lower' for a traditional cartesian orientation
## While extent defines the bounds, use ylim(min, max) and xlim(min, max) to set the limits of the axes

## Constant Variables

waveHeight = np.array([[0.005],[0.01],[0.015],[0.02],[0.025],[0.03],[0.035],[0.04],[0.045],[0.05],[0.055],[0.06],[0.065],[0.07],[0.075],[0.08],[0.085],[0.09],[0.095],[0.1]])
depth = np.array([[0.05,0.055, 0.06, 0.065, 0.07, 0.075, 0.08, 0.085, 0.09, 0.095, 0.1, 0.105, 0.11, 0.115, 0.12, 0.125, 0.13, 0.135, 0.14, 0.145]])
startingDepth = 0.005

minWavelength = 1.4

rows = []

while True:
    flip = input("Minimum or Maximum Angle? (Type 'min' or 'max'): ")

    if flip == 'max':
        angleRange = np.linspace(89, 1, 10000)
        break

    elif flip == 'min':
        angleRange = np.linspace(1, 89, 10000)
        break

    else:
        print("Invalid input. Please type 'min' or 'max'.")


for i in range(waveHeight.size):
    H = waveHeight[i][0]
    newRow = []

    for j in range(depth.size):
        D = depth[0][j]

        K = np.sqrt(3 * H / (4 * D ** 3))
        L = 2 * np.pi / K

        best = np.nan

        for testAngle in angleRange:

            constraint1 = np.tan(np.radians(testAngle)) > (8 * D / (D ** 2 - startingDepth ** 2)) * np.sqrt(H * D / 3)
            constraint2 = np.tan(np.radians(testAngle)) < 1.5 * (D / H) ** 1.5

            if constraint1 and constraint2:
                best = testAngle

                break
        newRow.append(best)
    rows.append(newRow)

K = np.sqrt(3 * waveHeight / (4 * depth ** 3))
L = 2 * np.pi / K

angleMatrix = np.array(rows)

anglePlot = plt.imshow(angleMatrix, cmap='viridis', origin='lower', extent=[depth.min(), depth.max(), waveHeight.min(), waveHeight.max()])

angleLevels = np.linspace(np.nanmin(angleMatrix), np.nanmax(angleMatrix), 20)
angleLines = plt.contour(depth.ravel(), waveHeight.ravel(), angleMatrix, levels=angleLevels, colors='black', linewidths=1)
plt.clabel(angleLines, inline=True, fontsize=8, fmt='Angle = %.1f°')

plt.fill_between(depth.ravel(), 0.78 * depth.ravel(), waveHeight.max(), color="#FF2E00", alpha=0.5)
plt.plot(depth.ravel(), 0.78 * depth.ravel(), color='black', linestyle='-', linewidth=2)
plt.contour(depth.ravel(), waveHeight.ravel(), L, levels=[minWavelength], colors='black', linewidths=2)
plt.contourf(depth.ravel(), waveHeight.ravel(), L, levels=[minWavelength, L.max()], colors=["#FF2E00"], alpha=0.5)

plt.ylim(waveHeight.min(), waveHeight.max())

plt.xlabel('Depth (m)')
plt.ylabel('Wave Height (m)')

if flip == 'max':
    plt.colorbar(anglePlot, label='Maximum Angle (degrees)')
    plt.title('Maximum Angle by Depth and Wave Height for Starting Depth: ' + str(startingDepth) + 'm', fontsize=14, fontweight='bold')

elif flip == 'min':
    plt.colorbar(anglePlot, label='Minimum Angle (degrees)')
    plt.title('Minimum Angle by Depth and Wave Height for Starting Depth: ' + str(startingDepth) + 'm', fontsize=14, fontweight='bold')

plt.show()