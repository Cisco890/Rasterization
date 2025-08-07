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
    glow_intensity = rim
    purple = np.array([0.75, 0.2, 1.0], dtype=float)
    alpha = min(1.0, glow_intensity * 0.7)
    glow_rgb = purple * glow_intensity
    return glow_rgb.tolist(), glow_intensity, alpha

def waveVertexShader(vertex, **kwargs):
    normal = normalize(kwargs.get("vertexNormal", [0, 0, 1]))
    amplitude = kwargs.get("amplitude", 0.15) * 3
    frequency = kwargs.get("frequency", 1.2) * 2.0

    x, y, z = vertex[0], vertex[1], vertex[2]
    wave = np.sin(frequency * x) * np.cos(frequency * y)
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

def copperFragmentShader(base_color, normal, view_dir):

    copper_color = np.array([0.72, 0.45, 0.2], dtype=float)  
    
    light_dir = normalize(np.array([0.5, 0.8, 0.6]))
    
    ambient = 0.25
    
    ndotl = max(0.0, np.dot(normal, light_dir))
    diffuse = ndotl * 0.8
    
    reflect_dir = 2.0 * np.dot(normal, light_dir) * normal - light_dir
    reflect_dir = normalize(reflect_dir)
    spec_intensity = max(0.0, np.dot(reflect_dir, view_dir))
    specular = (spec_intensity ** 20) * 0.7 
    
    ndotv = max(0.0, np.dot(normal, view_dir))
    fresnel = (1.0 - ndotv) ** 2.0
    
    final_color = copper_color * (ambient + diffuse)
    
    copper_specular = np.array([1.0, 0.8, 0.4])  
    final_color += copper_specular * specular
    
    rim_intensity = fresnel * 0.35
    rim_color = np.array([0.9, 0.7, 0.3])
    final_color += rim_intensity * rim_color
    
    final_color = np.clip(final_color, 0, 1)
    
    return final_color.tolist(), 1.0

def bwFragmentShader(base_color, normal, view_dir):

    light_dir = normalize(np.array([0.0, 0.0, 1.0]))
    ndotl = max(0.0, np.dot(normal, light_dir))
    ndotv = max(0.0, np.dot(normal, view_dir))

    if ndotv < 0.3:
        return [0.0, 0.0, 0.0], 1.0

    if ndotl > 0.5:
        return [1.0, 1.0, 1.0], 1.0
    else:
        return [0.0, 0.0, 0.0], 1.0
