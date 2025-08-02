import numpy as np
from math import tan, radians

def look_at(eye, target, up):
    eye = np.array(eye, dtype=float)
    target = np.array(target, dtype=float)
    up = np.array(up, dtype=float)

    z = eye - target
    z = z / np.linalg.norm(z)
    x = np.cross(up, z)
    x = x / np.linalg.norm(x)
    y = np.cross(z, x)

    # matriz de rotación y traslación combinada
    mat = np.matrix([
        [x[0], x[1], x[2], -np.dot(x, eye)],
        [y[0], y[1], y[2], -np.dot(y, eye)],
        [z[0], z[1], z[2], -np.dot(z, eye)],
        [0,    0,    0,     1]
    ])
    return mat

def perspective(fov_deg, aspect, near, far):
    f = 1.0 / tan(radians(fov_deg) / 2)
    q = far / (far - near)
    return np.matrix([
        [f / aspect, 0, 0,          0],
        [0,          f, 0,          0],
        [0,          0, q, -near * q],
        [0,          0, 1,          0]
    ])
