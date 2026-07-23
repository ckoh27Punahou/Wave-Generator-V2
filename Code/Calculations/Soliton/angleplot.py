import numpy as np
import matplotlib.pyplot as plt

## Column Notation: ([[1], [2], [3], [4], [5], [6], [7], [8], [9], [10]])
## Row Notation: ([[1, 2, 3, 4, 5, 6, 7, 8, 9, 10]])

## Contour Notation: (x-label, y-label, z-value, z-value mark level, colors, linewidths)

## Line Notation: (x-label, y-label, color, linestyle, linewidth)
## Color Map Notation: (z-value, colormap, origin, extent) -- origin should ALWAYS be 'lower' for a traditional cartesian orientation
## While extent defines the bounds, use ylim(min, max) and xlim(min, max) to set the limits of the axes

## This is ONLY for soliton waves

## Changing Variables

testAngle = 79
startingDepthIndex = 7
minWavelength = 1.4 * 3.28084 # 1.4 m converted to feet

## Constant Variables

waveHeight = np.array([[0.005],[0.01],[0.015],[0.02],[0.025],[0.03],[0.035],[0.04],[0.045],[0.05],[0.055],[0.06],[0.065],[0.07],[0.075],[0.08],[0.085],[0.09],[0.095],[0.1]])
depth = np.array([[0.05,0.055, 0.06, 0.065, 0.07, 0.075, 0.08, 0.085, 0.09, 0.095, 0.1, 0.105, 0.11, 0.115, 0.12, 0.125, 0.13, 0.135, 0.14, 0.145]])
startingDepth = np.array([[0.005, 0.01, 0.015, 0.02, 0.025, 0.03, 0.035, 0.04, 0.045, 0.05, 0.055, 0.06, 0.065, 0.07, 0.075, 0.08, 0.085, 0.09, 0.095, 0.1]])

WH = waveHeight.reshape(-1,1,1)
D = depth.reshape(1,-1,1)
SD = startingDepth.reshape(1,1,-1)

WHW = waveHeight.reshape(-1,1)
DW = depth.reshape(1,-1)

L = 2 * np.pi * np.sqrt(4 * np.power(DW, 3) / (3 * WHW)) * 3.28084

## Angle Matrix Calculation

angleMatrix = np.arctan((4*WH) / ((np.sqrt(3*WH/(4 * D ** 3))) * ((D * 0.85 - SD) ** 2 + 2 * (D * 0.85 - SD) * SD))) * (180/np.pi)
angleMatrix = np.where(0.85*D - SD > 0, angleMatrix, np.nan)

## Creating interspersed angle levels for contour lines

angleLevels = np.linspace(75, 85, 15)

## Plotting angle heat map + angle countour lines

plt.imshow(L, cmap='viridis', origin='lower', extent=[depth.min(), depth.max(), waveHeight.min(), waveHeight.max()])
plt.colorbar(label='Wavelength (ft)')

angleLines = plt.contour(depth.ravel(), waveHeight.ravel(), angleMatrix[:,:,startingDepthIndex], levels=angleLevels, colors='green', linewidths=2)
plt.clabel(angleLines, inline=True, fontsize=8, fmt='Angle = %.1f°')

angleTest = plt.contour(depth.ravel(), waveHeight.ravel(), angleMatrix[:,:,startingDepthIndex], levels=[testAngle], colors='steelblue', linewidths=3)
plt.clabel(angleTest, inline=True, fontsize=12, fmt='Test Angle = %.1f°')

## Wavelength validity blocks

plt.fill_between(depth.ravel(), 0.78 * depth.ravel(), waveHeight.max(), color="#FF2E00", alpha=0.5)
plt.plot(depth.ravel(), 0.78 * depth.ravel(), color='black', linestyle='-', linewidth=2)
plt.contour(depth.ravel(), waveHeight.ravel(), L, levels=[minWavelength], colors='black', linewidths=2)
plt.contourf(depth.ravel(), waveHeight.ravel(), L, levels=[minWavelength, L.max()], colors=["#FF2E00"], alpha=0.5)

## Changing the coordinate display to show depth and wave height instead of pixel coordinates

axes = plt.gca()
axes.format_coord = lambda x, y: f"Depth (m) = {x:.3f}, Wave Height (m) = {y:.3f}"

## Limiting y-axis to block extension line

plt.ylim(waveHeight.min(), waveHeight.max())

## Labeling the graph

plt.xlabel('Depth (m)')
plt.ylabel('Wave Height (m)')
plt.title('Required Wedge Angle for Starting Depth ' + str(startingDepth[0, startingDepthIndex]) + ' m', fontsize=14, fontweight='bold')

## Iterative Min Solver

invalid = (WH / D <= 0.78) & (WH / D >= 0.05)
angleMatrix = np.where(invalid, angleMatrix, np.nan)

## Showing the Graph

plt.show()
