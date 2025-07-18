import pygame
import random
from gl import Renderer, TRIANGLES
from model import Model
from shaders import vertexShader
from BMP_Writer import GenerateBMP

OBJ_PATH = "Frying_Pan.obj"
WIDTH, HEIGHT = 800, 600
PADDING = 0.8  

def parse_obj(path):
    verts, faces = [], []
    with open(path, "r") as f:
        for line in f:
            parts = line.strip().split()
            if not parts: continue

            if parts[0] == "v":
                verts.append(tuple(map(float, parts[1:4])))
            elif parts[0] == "f":
                idxs = [int(p.split("/")[0]) - 1 for p in parts[1:]]
                if len(idxs) == 3:
                    faces.append(tuple(idxs))
                elif len(idxs) > 3:
                    for i in range(1, len(idxs)-1):
                        faces.append((idxs[0], idxs[i], idxs[i+1]))
    return verts, faces

def main():
    verts, faces = parse_obj(OBJ_PATH)
    xs = [v[0] for v in verts]
    ys = [v[1] for v in verts]
    minX, maxX = min(xs), max(xs)
    minY, maxY = min(ys), max(ys)
    objW, objH = maxX - minX, maxY - minY

    scaleFactor = min(WIDTH, HEIGHT) * PADDING / max(objW, objH)
    centerX = (minX + maxX) / 2
    centerY = (minY + maxY) / 2

    triangles = []
    colors = []
    for tri in faces:
        triangles.append([verts[i] for i in tri])
        colors.append((random.random(), random.random(), random.random()))

    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Frying Pan — Triángulos Coloridos")
    clock = pygame.time.Clock()
    rend = Renderer(screen)

    running = True
    while running:
        clock.tick(60)
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                running = False

        rend.glClear()

        for (A, B, C), color in zip(triangles, colors):

            Ax = (A[0] - centerX) * scaleFactor + WIDTH/2
            Ay = (A[1] - centerY) * scaleFactor + HEIGHT/2
            Bx = (B[0] - centerX) * scaleFactor + WIDTH/2
            By = (B[1] - centerY) * scaleFactor + HEIGHT/2
            Cx = (C[0] - centerX) * scaleFactor + WIDTH/2
            Cy = (C[1] - centerY) * scaleFactor + HEIGHT/2

            rend.glColor(*color)
            rend.glTriangle((Ax, Ay), (Bx, By), (Cx, Cy))

        pygame.display.flip()

    GenerateBMP("triangulos.bmp", WIDTH, HEIGHT, 3, rend.frameBuffer)
    pygame.quit()

if __name__ == "__main__":
    main()
