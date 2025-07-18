import pygame
from gl import Renderer, LINES
from model import Model
from shaders import vertexShader
from BMP_Writer import GenerateBMP

OBJ_PATH = "Frying_Pan.obj"
WIDTH, HEIGHT = 800, 600

def parse_obj(path):
    verts, faces = [], []
    with open(path, "r") as f:
        for line in f:
            parts = line.split()
            if not parts: continue
            if parts[0] == "v":
                verts.append(tuple(map(float, parts[1:4])))
            elif parts[0] == "f":
                idxs = [int(p.split("/")[0]) - 1 for p in parts[1:]]
                if len(idxs) == 3:
                    faces.append(idxs)
                elif len(idxs) > 3:
                    for i in range(1, len(idxs)-1):
                        faces.append((idxs[0], idxs[i], idxs[i+1]))
    return verts, faces

def build_wire_model(verts, faces):
    model = Model()
    model.vertexShader = vertexShader
    for tri in faces:
        for vi in tri:
            model.vertices.extend(verts[vi])
    return model

def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Frying Pan — Wireframe")
    clock = pygame.time.Clock()

    verts, faces = parse_obj(OBJ_PATH)


    xs = [v[0] for v in verts]
    ys = [v[1] for v in verts]

    minX, maxX = min(xs), max(xs)
    minY, maxY = min(ys), max(ys)

    objW, objH = maxX-minX, maxY-minY
    sf = min(WIDTH, HEIGHT) * 0.8 / max(objW, objH)
    cx, cy = (minX+maxX)/2, (minY+maxY)/2

    model = build_wire_model(verts, faces)
    model.scale = [sf, sf, sf]
    model.translation = [
        WIDTH/2 - cx * sf,
        HEIGHT/2 - cy * sf,
        0
    ]

    rend = Renderer(screen)
    rend.models = [model]
    rend.primitiveType = LINES

    running = True
    while running:
        clock.tick(60)
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                running = False

        rend.glClear()
        rend.glRender()
        pygame.display.flip()

    GenerateBMP("lineas.bmp", WIDTH, HEIGHT, 3, rend.frameBuffer)
    pygame.quit()

if __name__ == "__main__":
    main()
