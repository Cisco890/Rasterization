import numpy as np

def normalize(v):
    v = np.array(v, dtype=float)
    norm = np.linalg.norm(v)
    if norm == 0:
        return v
    return v / norm

def vertexShader(vertex, **kwargs):
    modelMatrix = kwargs["modelMatrix"]
    viewMatrix = kwargs.get("viewMatrix", np.identity(4))
    projMatrix = kwargs.get("projMatrix", np.identity(4))

    vt = np.array([vertex[0], vertex[1], vertex[2], 1.0], dtype=float).reshape(4,1)
    transformed = projMatrix @ viewMatrix @ modelMatrix @ vt
    transformed = np.asarray(transformed).flatten()
    w = transformed[3] if abs(transformed[3]) > 1e-6 else 1.0
    x = transformed[0] / w
    y = transformed[1] / w
    z = transformed[2] / w
    return [x, y, z]

def radioactive_fragment_shader(base_color, normal, view_dir, time):

    ndotv = max(0.0, np.dot(normal, view_dir))
    rim = (1 - ndotv) ** 3.0
    pulse = 0.7 + 0.3 * np.sin(time * 3.5)
    pulse = max(0.0, pulse)
    glow_intensity = rim * pulse
    purple = np.array([0.75, 0.2, 1.0], dtype=float)
    alpha = min(1.0, glow_intensity * 0.7)
    glow_rgb = purple * glow_intensity
    return glow_rgb.tolist(), glow_intensity, alpha

def waveVertexShader(vertex, **kwargs):

    normal = normalize(kwargs.get("vertexNormal", [0, 0, 1]))
    time = kwargs.get("time", 0.0)
    amplitude = kwargs.get("amplitude", 0.04)
    frequency = kwargs.get("frequency", 1.2)
    speed = kwargs.get("speed", 0.4)

    x, y, z = vertex[0], vertex[1], vertex[2]
    wave = np.sin(frequency * x + time * speed) * np.cos(frequency * y + time * speed)
    displacement = normal * wave * amplitude

    displaced = [x + displacement[0],
                 y + displacement[1],
                 z + displacement[2]]

    modelMatrix = kwargs["modelMatrix"]
    viewMatrix = kwargs.get("viewMatrix", np.identity(4))
    projMatrix = kwargs.get("projMatrix", np.identity(4))

    vt = np.array([displaced[0], displaced[1], displaced[2], 1.0], dtype=float).reshape(4,1)
    transformed = projMatrix @ viewMatrix @ modelMatrix @ vt
    transformed = np.asarray(transformed).flatten()
    w = transformed[3] if abs(transformed[3]) > 1e-6 else 1.0
    x_t = transformed[0] / w
    y_t = transformed[1] / w
    z_t = transformed[2] / w
    return [x_t, y_t, z_t]

def waveFragmentShader(base_color, normal, view_dir):
    """
    Iluminación difusa suave que mezcla con el color base.
    """
    light_dir = normalize(np.array([0.4, 0.7, 0.5]))
    ambient = 0.35
    diff = max(0.0, np.dot(normal, light_dir))

    base = np.array(base_color, dtype=float)
    color = base * (ambient + 0.65 * diff)

    ndotv = max(0.0, np.dot(normal, view_dir))
    edge = 0.03 * (1 - ndotv)
    color = np.clip(color + edge, 0, 1)

    return color.tolist(), 1.0
