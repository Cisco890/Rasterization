class Renderer(object):
    def __init__(self, screen):
        self.screen = screen
        _, _, self.width, self.height = screen.get_rect()
        self.glColor(1, 1, 1)  # Default color white
        self.clearColor = [0, 0, 0]  # Default clear color black
        self.frameBuffer = [[self.clearColor[:] for _ in range(self.height)] for _ in range(self.width)]

    def glclearColor(self, r, g, b):
        # Valores de 0 a 1
        r = min(1, max(0, r))
        g = min(1, max(0, g))
        b = min(1, max(0, b))
        self.clearColor = [r, g, b]

    def glColor(self, r, g, b):
        r = min(1, max(0, r))
        g = min(1, max(0, g))
        b = min(1, max(0, b))
        self.currColor = [r, g, b]

    def glClear(self):
        color = [int(i * 255) for i in self.clearColor]
        self.frameBuffer = [[self.clearColor[:] for _ in range(self.height)] for _ in range(self.width)]  #comprension de listas
        self.screen.fill(color)

    def glPoint(self, x, y, color=None):
        x = round(x)
        y = round(y)
        if 0 <= x < self.width and 0 <= y < self.height:
            color = [int(i * 255) for i in (color or self.currColor)]
            self.screen.set_at((x, self.height - 1 - y), color)
            self.frameBuffer[x][y] = color

    def glLine(self, p0, p1, color=None):
        x0 = p0[0]
        y0 = p0[1]
        x1= p1[0]
        y1 = p1[1]

        #si el punto 0 es igual al punto 1 solo se dibuja un punto
        if x0 == x1 and y0 == y1:
            self.glPoint(x0, y0)
            return
        
        dy = abs(y1 - y0)
        dx = abs(x1 - x0)
        
        steep = dy > dx

        if steep:
            x0, y0 = y0, x0
            x1, y1 = y1, x1

        if x0 > x1:
            x0, x1 = x1, x0
            y0, y1 = y1, y0
        
        dy = abs(y1 - y0)
        dx = abs(x1 - x0)

        offset = 0
        limit = 0.75
        m = dy/ dx
        y = y0

        for x in range( round(x0), round(x1)+1):
            if steep:
                self.glPoint(y, x, color or self.currColor)

            else:
                self.glPoint(x, y, color or self.currColor)

            offset += m

            if offset >=limit:
                if y1 > y0:
                    y += 1
                else:
                    y -= 1

                limit+=1

    def flood_fill(self, x, y, fill_color):
        target_color = self.frameBuffer[x][y]
        fill_color_255 = [int(i * 255) for i in fill_color]

        # Si el color ya es el color de relleno, no hacer nada
        if target_color == fill_color_255:
            return

        stack = [(x, y)]
        while stack:
            cx, cy = stack.pop()
            if (0 <= cx < self.width and 0 <= cy < self.height and
                self.frameBuffer[cx][cy] == target_color):
                self.glPoint(cx, cy, fill_color)
                # Añadir vecinos
                stack.append((cx + 1, cy))
                stack.append((cx - 1, cy))
                stack.append((cx, cy + 1))
                stack.append((cx, cy - 1))



