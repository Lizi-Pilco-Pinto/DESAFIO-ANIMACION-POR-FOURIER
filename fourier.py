import os
from typing import List, Tuple, Iterator
from math import sqrt, sin, cos, atan2
from math import pi as PI
import pygame
import pygame.display as display
import pygame.event as events
import pygame.draw as draw
import pygame.gfxdraw as gfxdraw
import pygame.image as image
import pygame.transform as transform
from pygame.time import Clock
from dog import imagen

class Vec2d:
    def __init__(self, x=.0, y=.0):
        self.x = x
        self.y = y

    def __str__(self):
        return '(%d, %d)' % (self.x, self.y)

    def __add__(self, other):
        if isinstance(other, Vec2d):
            return Vec2d(self.x + other.x, self.y + other.y)
        elif len(other) == 2 and isinstance(other[0], (int, float)) and isinstance(other[1], (int, float)):
            return Vec2d(self.x + other[0], self.y + other[1])
        else:
            raise ValueError('+ No soportado')

    def __sub__(self, other):
        if isinstance(other, Vec2d):
            return Vec2d(self.x - other.x, self.y - other.y)
        elif len(other) == 2 and isinstance(other[0], (int, float)) and isinstance(other[1], (int, float)):
            return Vec2d(self.x - other[0], self.y - other[1])
        else:
            raise ValueError('- No soportado')

    def __mul__(self, other):
        if isinstance(other, (int, float)):
            return Vec2d(self.x * other, self.y * other)
        else:
            raise ValueError('* No soportado')

    def __div__(self, other):
        if isinstance(other, (int, float)):
            return Vec2d(self.x / other, self.y / other)
        else:
            raise ValueError('/ No soportado')

    @property
    def int_tuple(self) -> Tuple[int, int]:
        return (int(self.x), int(self.y))

    @property
    def float_tuple(self) -> Tuple[float, float]:
        return (float(self.x), float(self.y))

def mapf(value: float, a=(0, 1), b=(0, 1)) -> float:
    return b[0] + (value - a[0]) / (a[1] - a[0]) * (b[1] - b[0])


fondo = (246, 231, 198)
gris_oscuro = (  31,  31,  31 )
gris_nocturno   = (  63,  63,  63 )
gris        = ( 127, 127, 127 )
gris_claro  = ( 190, 190, 190 )
blanco      = ( 255, 255, 255 )
rojo         = ( 255,   0,   0 )
verde       = (   0, 255,   0 )
azul        = (   0,   0, 255 )
rojo_fuerte    = ( 220,  40,  40 )
verde_fuerte  = (  40, 220, 110 )
azul_fuerte   = (   0, 140, 230 )
color_trazo = (140, 120, 100) # café tenue
color_circulo = (200, 190, 170)   # gris cremoso
color_vectores = (255, 255, 255)  # blanco

ancho  = 800
alto = 600
titulo  = 'Caricatura con Fourier'
filtrar = False
marco_pantn = 30
marco_pant = 0
media = min(ancho, alto)
medio = Vec2d(ancho / 2, alto / 2)

class repeticiones:
    def __init__(self, k: int, X_k: complex):
        self.freq = k
        self.amp = sqrt(X_k.real ** 2 + X_k.imag ** 2)
        self.phase = atan2(X_k.imag, X_k.real)

    def __str__(self):
        return 'repeticiones(freq=%.5f, amp=%.5f, phase=%.5f)' % (self.freq, self.amp, self.phase)
    
#Fourier discreta
def dft(x: List[complex]) -> List[complex]:
    N = len(x)
    X = []
    for k in range(N):
        X_k = 0
        for n, x_n in enumerate(x):
            phi = 2.0 * PI * k * n / N
            X_k += x_n * complex(cos(phi), -sin(phi))
        X_k /= N
        X.append(X_k)
    return X

def sample(func, n, full=False) -> Iterator:
    for i in range(n + (1 if full else 0)):
        yield func(i / n)

aumento = False
escala = media * 0.25
tam_camino = 1
origen_camino = []
repeticioness = []
camino = []
t = 0
dt = 0

def setup() -> bool:
    global tam_camino, origen_camino, repeticioness, dt
    samples = imagen
    tam_camino = len(samples) - 20
    origen_camino = [(medio + Vec2d(*p) * escala).float_tuple for p in samples]
    fourier = dft([complex(*p) for p in samples])
    repeticioness = [repeticiones(k, X_k) for k, X_k in enumerate(fourier)]
    repeticioness = sorted(repeticioness, key=lambda w: w.amp, reverse=True)
    dt = PI * 2 / len(repeticioness)


def show(pantalla_caricatura):
    global t
    pantalla_caricatura.fill(fondo)
    draw.aalines(pantalla_caricatura, gris_oscuro, True, origen_camino)
    origen_f = medio
    for repeticiones in repeticioness:
        radius = mapf(repeticiones.amp, b=(0, escala))
        gfxdraw.aacircle(pantalla_caricatura, int(origen_f.x), int(origen_f.y), int(max(2, radius)), color_circulo)
        angle = t * repeticiones.freq + repeticiones.phase
        end_point = origen_f + (radius * cos(angle), radius * sin(angle))
        draw.aaline(pantalla_caricatura, blanco, origen_f.int_tuple, end_point.int_tuple)
        
        



        origen_f = end_point
    camino.append(origen_f.float_tuple)
    if len(camino) > tam_camino:
        camino.pop(0)
    if len(camino) > 1:
        draw.aalines(pantalla_caricatura, rojo_fuerte, False, camino)

    if aumento:
        escalad = transform.escala2x(pantalla_caricatura)
        pantalla_caricatura.fill(fondo)
        pantalla_caricatura.blit(escalad, (ancho / 2 - origen_f.x * 2, alto / 2 - origen_f.y * 2))
    t += dt
if __name__ == '__main__':
    pygame.init()
    pantalla_caricatura = display.set_mode((ancho, alto))
    display.set_caption(titulo)
    tiempo = Clock()
    setup()
    corrida_program = True
    while corrida_program:
        tiempo.tick(marco_pantn)
        for event in events.get():
            if event.type == pygame.QUIT:
                corrida_program = False
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                corrida_program = False
        show(pantalla_caricatura)
        display.flip()
        marco_pant += 1
    pygame.quit()
