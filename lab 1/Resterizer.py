import pygame
from gl import Renderer

width = 960
height = 540

screen = pygame.display.set_mode((width,height), pygame.SCALED)
clock = pygame.time.Clock()
rend = Renderer(screen)
color_p1 = (245/255, 235/255, 103/255)  # el color se divide para que el valor esté entre el rango de 0 y 1
color_p2 = (105/255, 182/255, 245/255)
color_p3 = (128/255, 237/255, 141/255)
color_p4 = (224/255, 128/255, 237/255)
color_p5 = (164/255, 237/255, 233/255)



isRunning = True
while isRunning:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            isRunning = False



    rend.glClear()  


    #poligono 1, Estrella
    Poligono1 =[(165, 380), (185, 360), (180, 330) ,(207, 345), (233, 330), (230, 360), (250, 380), (220, 385), (205, 410), (193, 383)]

    for x, y in Poligono1:
        rend.glPoint(x,y, color_p1)

    for i in range(len(Poligono1)):
        p0 = Poligono1[i]
        p1 = Poligono1[(i + 1) % len(Poligono1)]
        rend.glLine(p0, p1, color_p1) 

    # Usar flood fill para rellenar 
    rend.flood_fill(187, 370, color_p1)# se utiliza un punto que esté dentro del poligono para rellenar

    #poligono 2, Cuadrado
    Poligono2 =[(321, 335), (288, 286), (339, 251), (374, 302)]

    for x, y in Poligono2:
        rend.glPoint(x,y, color_p2)

    for i in range(len(Poligono2)):
        p0 = Poligono2[i]
        p1 = Poligono2[(i + 1) % len(Poligono2)]
        rend.glLine(p0, p1, color_p2) 

    # Usar flood fill para rellenar
    rend.flood_fill(329, 290, color_p2)


    #poligono 3, triungulo
    Poligono3 =[(377, 249), (411, 197), (436, 249)]

    for x, y in Poligono3:
        rend.glPoint(x,y, color_p3)

    for i in range(len(Poligono3)):
        p0 = Poligono3[i]
        p1 = Poligono3[(i + 1) % len(Poligono3)]
        rend.glLine(p0, p1, color_p3) 

    # Usar flood fill para rellenar 
    rend.flood_fill(420, 220, color_p3)


    #poligono 4, taza
    Poligono4 =[(413, 177), (448, 159), (502, 88), (553, 53), (535, 36), (676, 37), (660, 52),(750, 145), (761, 179), (672, 192), (659, 214), (615, 214), (632, 230), (580, 230),(597, 215), (552, 214), (517, 144), (466, 180)]

    for x, y in Poligono4:
        rend.glPoint(x, y, color_p4)

    for i in range(len(Poligono4)):
        p0 = Poligono4[i]
        p1 = Poligono4[(i + 1) % len(Poligono4)]
        rend.glLine(p0, p1, color_p4)

    # Usar flood fill para rellenar 
    rend.flood_fill(558, 153, color_p4)


    #poligono 5, hoyo
    Poligono5 =[(682, 175), (708, 120), (735, 148), (739, 170)
]

    for x, y in Poligono5:
        rend.glPoint(x, y, color_p5)

    for i in range(len(Poligono5)):
        p0 = Poligono5[i]
        p1 = Poligono5[(i + 1) % len(Poligono5)]
        rend.glLine(p0, p1, color_p5)

    # Usar flood fill para rellenar 
    rend.flood_fill(718, 153, color_p5)





    
    pygame.display.flip()
    clock.tick(60)

pygame.quit()


