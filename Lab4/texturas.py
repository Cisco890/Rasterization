import pygame
import sys
import numpy as np
from gl import Renderer, TRIANGLES, barycentric, sample_texture_nearest
from model import Model
from shaders import vertexShader, radioactive_fragment_shader, waveVertexShader, copperFragmentShader, bwFragmentShader
from BMP_Writer import GenerateBMP

OBJ_PATH = "hola.obj"
TEXTURE_PATH = "holaBMP.bmp"
WIDTH, HEIGHT = 800, 600
PADDING = 0.8

def normalize(v):
    v = np.array(v, dtype=float)
    norm = np.linalg.norm(v)
    if norm == 0:
        return v
    return v / norm

def compute_face_normal(A, B, C):
    A3 = np.array([A[0], A[1], A[2]], dtype=float)
    B3 = np.array([B[0], B[1], B[2]], dtype=float)
    C3 = np.array([C[0], C[1], C[2]], dtype=float)
    u = B3 - A3
    v = C3 - A3
    n = np.cross(u, v)
    norm = np.linalg.norm(n)
    if norm == 0:
        return np.array([0, 0, 1], dtype=float)
    return n / norm

def parse_obj_with_uv(path):
    verts = []
    texcoords = []
    faces = []
    with open(path, "r") as f:
        for line in f:
            parts = line.strip().split()
            if not parts:
                continue
            if parts[0] == "v":
                verts.append(tuple(map(float, parts[1:4])))
            elif parts[0] == "vt":
                texcoords.append(tuple(map(float, parts[1:3])))
            elif parts[0] == "f":
                face = []
                for p in parts[1:]:
                    comps = p.split("/")
                    v_idx = int(comps[0]) - 1
                    vt_idx = int(comps[1]) - 1 if len(comps) > 1 and comps[1] != "" else None
                    face.append((v_idx, vt_idx))
                if len(face) == 3:
                    faces.append(tuple(face))
                elif len(face) > 3:
                    for i in range(1, len(face)-1):
                        faces.append((face[0], face[i], face[i+1]))
    return verts, texcoords, faces

def transform_with_model_matrix(pos, model_matrix):
    vec = np.array([pos[0], pos[1], pos[2], 1.0], dtype=float).reshape(4,1)
    transformed = model_matrix @ vec
    transformed = np.asarray(transformed).flatten()
    w = transformed[3] if abs(transformed[3]) > 1e-6 else 1.0
    x = transformed[0] / w
    y = transformed[1] / w
    z = transformed[2] / w
    return [x, y, z]

def project(p):
    x, y, z = p
    factor = 1 / (1 + z * 0.001)
    return [x * factor, y * factor, z]

def blend(src_rgb, dst_rgb, alpha):
    src = np.array(src_rgb, dtype=float)
    dst = np.array(dst_rgb, dtype=float)
    return (alpha * src + (1 - alpha) * dst).tolist()

def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Shaders (R=radioactive, T=waves, C=copper, M=bw)")
    clock = pygame.time.Clock()
    pygame.font.init()
    font = pygame.font.SysFont(None, 24)

    verts, texcoords, faces = parse_obj_with_uv(OBJ_PATH)
    texture = pygame.image.load(TEXTURE_PATH).convert()

    # precompute vertex normals
    vertex_normals = [np.array([0.0,0.0,0.0], dtype=float) for _ in verts]
    for face in faces:
        i0, _ = face[0]
        i1, _ = face[1]
        i2, _ = face[2]
        v0 = np.array(verts[i0], dtype=float)
        v1 = np.array(verts[i1], dtype=float)
        v2 = np.array(verts[i2], dtype=float)
        u = v1 - v0
        v_ = v2 - v0
        fn = np.cross(u, v_)
        if np.linalg.norm(fn) != 0:
            fn = fn / np.linalg.norm(fn)
        vertex_normals[i0] += fn
        vertex_normals[i1] += fn
        vertex_normals[i2] += fn
    vertex_normals = [normalize(n) for n in vertex_normals]

    rend = Renderer(screen)
    rend.primitiveType = TRIANGLES
    rend.glBindTexture(texture)

    model = Model()
    model.vertexShader = vertexShader

    xs = [v[0] for v in verts]
    ys = [v[1] for v in verts]
    minX, maxX = min(xs), max(xs)
    minY, maxY = min(ys), max(ys)
    objW = maxX - minX if maxX - minX != 0 else 1
    objH = maxY - minY if maxY - minY != 0 else 1
    scaleFactor = min(WIDTH, HEIGHT) * PADDING / max(objW, objH)
    scaleFactor *= 0.8
    centerX = (minX + maxX) / 2
    centerY = (minY + maxY) / 2
    model.scale = [scaleFactor, scaleFactor, scaleFactor]
    model.translation = [
        WIDTH/2 - centerX * scaleFactor,
        HEIGHT/2 - centerY * scaleFactor,
        0
    ]

    use_radioactive = False
    use_waves = False
    use_copper = False
    use_bw = False
    start_time = pygame.time.get_ticks() / 1000.0

    running = True
    while running:
        dt = clock.tick(60) / 1000.0
        current_time = pygame.time.get_ticks() / 1000.0 - start_time

        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                running = False
            elif ev.type == pygame.KEYDOWN:
                if ev.key == pygame.K_r:
                    use_radioactive = not use_radioactive
                    print("Radioactive shader:", "ON" if use_radioactive else "OFF")
                elif ev.key == pygame.K_t:
                    use_waves = not use_waves
                    print("Wave shader:", "ON" if use_waves else "OFF")
                elif ev.key == pygame.K_c:
                    use_copper = not use_copper
                    print("Copper shader:", "ON" if use_copper else "OFF")
                elif ev.key == pygame.K_m:
                    use_bw = not use_bw
                    print("B/W shader:", "ON" if use_bw else "OFF")

        rend.glClear()
        model_matrix = model.GetModelMatrix()

        for face in faces:
            idx0, vt0 = face[0]
            idx1, vt1 = face[1]
            idx2, vt2 = face[2]

            n0 = vertex_normals[idx0]
            n1 = vertex_normals[idx1]
            n2 = vertex_normals[idx2]

            if use_waves:
                A = waveVertexShader(verts[idx0],
                                     modelMatrix=model_matrix,
                                     viewMatrix=np.identity(4),
                                     projMatrix=np.identity(4),
                                     vertexNormal=n0,
                                     time=current_time,
                                     amplitude=0.04,
                                     frequency=1.2,
                                     speed=0.4)
                B = waveVertexShader(verts[idx1],
                                     modelMatrix=model_matrix,
                                     viewMatrix=np.identity(4),
                                     projMatrix=np.identity(4),
                                     vertexNormal=n1,
                                     time=current_time,
                                     amplitude=0.04,
                                     frequency=1.2,
                                     speed=0.4)
                C = waveVertexShader(verts[idx2],
                                     modelMatrix=model_matrix,
                                     viewMatrix=np.identity(4),
                                     projMatrix=np.identity(4),
                                     vertexNormal=n2,
                                     time=current_time,
                                     amplitude=0.04,
                                     frequency=1.2,
                                     speed=0.4)
            else:
                A = vertexShader(verts[idx0],
                                modelMatrix=model_matrix,
                                viewMatrix=np.identity(4),
                                projMatrix=np.identity(4))
                B = vertexShader(verts[idx1],
                                modelMatrix=model_matrix,
                                viewMatrix=np.identity(4),
                                projMatrix=np.identity(4))
                C = vertexShader(verts[idx2],
                                modelMatrix=model_matrix,
                                viewMatrix=np.identity(4),
                                projMatrix=np.identity(4))

            def unpack(vs, vt_idx):
                x, y, z = vs[0], vs[1], vs[2]
                u, v = (0, 0)
                if vt_idx is not None and vt_idx < len(texcoords):
                    u, v = texcoords[vt_idx]
                return [x, y, z, u, v]

            A_uv = unpack(A, vt0)
            B_uv = unpack(B, vt1)
            C_uv = unpack(C, vt2)

            xs2 = [A_uv[0], B_uv[0], C_uv[0]]
            ys2 = [A_uv[1], B_uv[1], C_uv[1]]
            x_min = max(0, int(min(xs2)))
            x_max = min(rend.width - 1, int(max(xs2)))
            y_min = max(0, int(min(ys2)))
            y_max = min(rend.height - 1, int(max(ys2)))

            for x in range(x_min, x_max + 1):
                for y in range(y_min, y_max + 1):
                    bc = barycentric((A_uv[0], A_uv[1]), (B_uv[0], B_uv[1]), (C_uv[0], C_uv[1]), (x, y))
                    if bc is None:
                        continue
                    w0, w1, w2 = bc
                    if w0 < 0 or w1 < 0 or w2 < 0:
                        continue

                    z = w0 * A_uv[2] + w1 * B_uv[2] + w2 * C_uv[2]
                    interp_normal = normalize(w0 * n0 + w1 * n1 + w2 * n2)
                    view_dir = np.array([0, 0, 1], dtype=float)

                    u = w0 * A_uv[3] + w1 * B_uv[3] + w2 * C_uv[3]
                    v = w0 * A_uv[4] + w1 * B_uv[4] + w2 * C_uv[4]
                    tex_color = sample_texture_nearest(rend.activeTexture, u, v)
                    base_color = np.array(tex_color, dtype=float) / 255.0

                    if use_radioactive:
                        glow_rgb, glow_intensity, alpha = radioactive_fragment_shader(base_color.tolist(), interp_normal, view_dir, current_time)
                        existing = np.array(rend.frameBuffer[x][y], dtype=float) / 255.0
                        final_color = (alpha * np.array(glow_rgb) + (1 - alpha) * existing).tolist()
                    elif use_copper:
                        copper_rgb, alpha = copperFragmentShader(base_color.tolist(), interp_normal, view_dir)
                        final_color = copper_rgb
                    elif use_bw:
                        bw_rgb, alpha = bwFragmentShader(base_color.tolist(), interp_normal, view_dir)
                        final_color = bw_rgb
                    else:
                        final_color = base_color.tolist()

                    rend.glPoint(x, y, final_color, z=z)

        status = f"Radioactive: {'ON' if use_radioactive else 'OFF'} (R)  Waves: {'ON' if use_waves else 'OFF'} (T)  Copper: {'ON' if use_copper else 'OFF'} (C)  B/W: {'ON' if use_bw else 'OFF'} (M) "
        surf = font.render(status, True, (255,255,255))
        screen.blit(surf, (10,10))

        pygame.display.flip()

    pygame.quit()
    GenerateBMP("Textura_shader_combined.wav.bmp", rend.frameBuffer)

if __name__ == "__main__":
    main()
