import numpy as np
import matplotlib.pyplot as plt

## Column Notation: ([[1], [2], [3], [4], [5], [6], [7], [8], [9], [10]])
## Row Notation: ([[1, 2, 3, 4, 5, 6, 7, 8, 9, 10]])
## Contour Notation: (x-label, y-label, z-value, z-value mark level, colors, linewidths)
## Line Notation: (x-label, y-label, color, linestyle, linewidth)

## This is ONLY for soliton waves

waveHeight = np.array([[0.005],[0.01],[0.015],[0.02],[0.025],[0.03],[0.035],[0.04],[0.045],[0.05],[0.055],[0.06],[0.065],[0.07],[0.075],[0.08],[0.085],[0.09],[0.095],[0.1],[0.105]])
depth = np.array([[0.05,0.055, 0.06, 0.065, 0.07, 0.075, 0.08, 0.085, 0.09, 0.095, 0.1, 0.105, 0.11, 0.115, 0.12, 0.125, 0.13, 0.135, 0.14, 0.145]])
threshold = 1.5

waveHeightSave = waveHeight.copy()
depthSave = depth.copy()

waveHeight = waveHeight * 3
depth = 4 * np.power(depth, 3)
depth = 1/depth


waveNumber = np.sqrt(waveHeight @ depth)
wavelength = 2 * np.pi / waveNumber
effectiveWavelength = 5.2933 / waveNumber

contourLines = np.linspace(wavelength.min(), 2, 10)

##plot = plt.imshow(wavelength, cmap='viridis', origin='lower', extent=[depthSave.min(), depthSave.max(), waveHeightSave.min(), waveHeightSave.max()]) -- this is for a color map; swapped out in favor of contour lines

labelLines = plt.contour(depthSave.ravel(), waveHeightSave.ravel(), wavelength, levels=contourLines, colors='blue', linewidths=2)

plt.clabel(labelLines, inline=True, fontsize=12, fmt='L = %.2fm')

plt.contour(depthSave.ravel(), waveHeightSave.ravel(), wavelength, levels=[threshold], colors='black', linewidths=2)

plt.contourf(depthSave.ravel(), waveHeightSave.ravel(), wavelength, levels=[threshold, wavelength.max()], colors=["#FF2E00"], alpha=0.9)

axes = plt.gca()
axes.format_coord = lambda x, y: f"Depth (m) = {x:.3f}, Wave Height (m) = {y:.3f}"

plt.fill_between(depthSave.ravel(), 0.78 * depthSave.ravel(), waveHeightSave.max(), color="#FF2E00", alpha=0.9)
plt.plot(depthSave.ravel(), 0.78 * depthSave.ravel(), color='black', linestyle='-', linewidth=2)

plt.xlabel('Depth (m)')
plt.ylabel('Wave Height (m)')

plt.ylim(waveHeightSave.min(), waveHeightSave.max())

plt.title('Wavelength by Depth and Wave Height', fontsize=14, fontweight='bold')

## plt.colorbar(plot) -- labels for the colormap

plt.show()
