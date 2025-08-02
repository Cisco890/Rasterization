import pygame
import sys
import numpy as np
from gl import Renderer, TRIANGLES
from model import Model
from shaders import vertexShader
from BMP_Writer import GenerateBMP

OBJ_PATH = "hola.obj"
TEXTURE_PATH = "holaBMP.bmp"  # tu BMP de textura
WIDTH, HEIGHT = 800, 600
PADDING = 0.8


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
    # pos: (x,y,z); model_matrix is likely np.matrix 4x4
    vec = np.array([pos[0], pos[1], pos[2], 1.0], dtype=float).reshape(4,1)
    transformed = model_matrix @ vec  # could be np.matrix
    transformed = np.asarray(transformed).flatten()  # force ndarray shape (4,)
    w = transformed[3] if abs(transformed[3]) > 1e-6 else 1.0
    x = transformed[0] / w
    y = transformed[1] / w
    z = transformed[2] / w
    return [x, y, z]

def project(p):
    x, y, z = p
    # simple perspective-like effect so rotation in X/Y shows
    factor = 1 / (1 + z * 0.001)
    return [x * factor, y * factor, z]

def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Textured Rotating Model")
    clock = pygame.time.Clock()

    verts, texcoords, faces = parse_obj_with_uv(OBJ_PATH)
    texture = pygame.image.load("holaBMP.bmp").convert()




    rend = Renderer(screen)
    rend.primitiveType = TRIANGLES
    rend.glBindTexture(texture)

    model = Model()
    model.vertexShader = vertexShader

    # Bounding box para centrar y escalar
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

    running = True
    while running:
        dt = clock.tick(60) / 1000.0
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                running = False



        rend.glClear()

        model_matrix = model.GetModelMatrix()

        for face in faces:
            tri = []
            for (v_idx, vt_idx) in face:
                pos = verts[v_idx]
                transformed_pos = transform_with_model_matrix(pos, model_matrix)
                projected = project(transformed_pos)
                u, v = (0, 0)
                if vt_idx is not None and vt_idx < len(texcoords):
                    u, v = texcoords[vt_idx]
                tri.append([projected[0], projected[1], projected[2], u, v])
            A, B, C = tri
            rend.glTexturedTriangle(A, B, C)

        pygame.display.flip()

    pygame.quit()
    GenerateBMP("Textura.bmp", rend.frameBuffer)

if __name__ == "__main__":
    main()
