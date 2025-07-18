import pygame
from gl import Renderer, POINTS
from model import Model
from shaders import vertexShader
from BMP_Writer import GenerateBMP

OBJ_PATH = "Frying_Pan.obj"
WIDTH, HEIGHT = 800, 600

def parse_vertices(path):
    verts = []
    with open(path, "r") as f:
        for line in f:
            parts = line.split()
            if parts and parts[0] == "v":
                x, y, z = map(float, parts[1:4])
                verts.append((x, y, z))
    return verts

def build_points_model(verts):
    model = Model()
    model.vertexShader = vertexShader

    for x, y, z in verts:
        model.vertices.extend((x, y, z))

    return model

def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Frying Pan — Puntos")
    clock = pygame.time.Clock()

   
    verts = parse_vertices(OBJ_PATH)
    xs = [v[0] for v in verts]
    ys = [v[1] for v in verts]
    minX, maxX = min(xs), max(xs)
    minY, maxY = min(ys), max(ys)

    objW = maxX - minX
    objH = maxY - minY
    sf = min(WIDTH, HEIGHT) * 0.9 / max(objW, objH)

    cx = (minX + maxX) / 2
    cy = (minY + maxY) / 2

    model = build_points_model(verts)
    model.scale = [sf, sf, sf]
    model.translation = [
        WIDTH/2 - cx * sf,
        HEIGHT/2 - cy * sf,
        0
    ]

    rend = Renderer(screen)
    rend.models = [model]
    rend.primitiveType = POINTS

    running = True
    while running:
        clock.tick(60)
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                running = False

        rend.glClear()
        rend.glRender()
        pygame.display.flip()

    GenerateBMP("puntos.bmp", WIDTH, HEIGHT, 3, rend.frameBuffer)
    pygame.quit()

if __name__ == "__main__":
    main()
