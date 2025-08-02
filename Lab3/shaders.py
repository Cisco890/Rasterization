import numpy as np

def vertexShader(vertex, **kwargs):
    modelMatrix = kwargs["modelMatrix"]
    viewMatrix = kwargs.get("viewMatrix", np.identity(4))
    projMatrix = kwargs.get("projMatrix", np.identity(4))

    vt = np.array([vertex[0], vertex[1], vertex[2], 1.0], dtype=float).reshape(4,1)
    # Modelo -> mundo -> cámara -> clip
    transformed = projMatrix @ viewMatrix @ modelMatrix @ vt  # 4x1
    transformed = np.asarray(transformed).flatten()
    w = transformed[3] if abs(transformed[3]) > 1e-6 else 1.0
    x = transformed[0] / w
    y = transformed[1] / w
    z = transformed[2] / w
    return [x, y, z]
