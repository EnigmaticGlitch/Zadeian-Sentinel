import numpy as np
import matplotlib.pyplot as plt
from matplotlib import cm
from mpl_toolkits.mplot3d import Axes3D

def generate_simple_perlin_noise(shape, res):
    def fade(t): return 6 * t**5 - 15 * t**4 + 10 * t**3

    lin_x = np.linspace(0, res[0], shape[0], endpoint=False)
    lin_y = np.linspace(0, res[1], shape[1], endpoint=False)
    x, y = np.meshgrid(lin_x, lin_y)
    xi, yi = x.astype(int), y.astype(int)
    xf, yf = x - xi, y - yi
    u, v = fade(xf), fade(yf)

    gradients = np.random.rand(res[0]+1, res[1]+1, 2) * 2 - 1
    gradients /= np.linalg.norm(gradients, axis=2, keepdims=True)

    def gradient(ix, iy):
        return gradients[ix % res[0], iy % res[1]]

    def dot_grid(ix, iy, x, y):
        g = gradient(ix, iy)
        dx, dy = x - ix, y - iy
        return g[...,0]*dx + g[...,1]*dy

    n00 = dot_grid(xi, yi, x, y)
    n10 = dot_grid(xi + 1, yi, x, y)
    n01 = dot_grid(xi, yi + 1, x, y)
    n11 = dot_grid(xi + 1, yi + 1, x, y)

    nx0 = n00 * (1 - u) + n10 * u
    nx1 = n01 * (1 - u) + n11 * u
    nxy = nx0 * (1 - v) + nx1 * v
    return nxy

shape = (100, 100)
res = (6, 6)
noise = generate_simple_perlin_noise(shape, res)
x = np.linspace(-5, 5, shape[0])
y = np.linspace(-5, 5, shape[1])
X, Y = np.meshgrid(x, y)

fig = plt.figure(figsize=(9, 6))
ax = fig.add_subplot(111, projection='3d')
ax.plot_surface(X, Y, noise, cmap=cm.inferno, edgecolor='none')
ax.set_title("Smooth Perlin-like 3D Noise Terrain")
plt.show()