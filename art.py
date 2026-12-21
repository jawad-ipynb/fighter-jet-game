import random, pygame as pg
from settings import W, H
def jet(size, col, enemy=False, bomber=False):
    s = pg.Surface((100, 100), pg.SRCALPHA)
    dark = [int(c*.65) for c in col]; lite = [min(255, c+45) for c in col]
    def poly(c, pts, mirror=False):
        pg.draw.polygon(s, c, pts)
        if mirror: pg.draw.polygon(s, c, [(100-x, y) for x, y in pts])
    if bomber:
        poly(col, [(46,30),(1,62),(2,72),(46,62)], True)
        for x in (18, 30, 66, 78): pg.draw.ellipse(s, dark, (x, 46, 9, 22))
    else:
        poly(col, [(44,38),(8,68),(8,76),(44,70)], True)
        poly((210,210,215), [(8,60),(11,60),(11,80),(8,80)], True)   # wingtip missiles
        poly((190,60,50), [(12,66),(9,60),(8,66)], True)
    poly(dark, [(44,70),(28,88),(30,93),(45,86)], True)              # tail planes
    poly(col, [(50,2),(56,18),(58,70),(55,90),(45,90),(42,70),(44,18)])
    poly(lite, [(50,4),(50,88),(45,88),(43,70),(45,18)])
    poly(dark, [(49,62),(51,62),(52,88),(48,88)])                    # tail fin
    pg.draw.ellipse(s, (30,50,80), (45,20,10,24)); pg.draw.ellipse(s, (150,210,255), (47,23,3,11))
    s = pg.transform.smoothscale(s, (size, size))
    return pg.transform.flip(s, False, True) if enemy else s
class Background:
    def __init__(self):
        self.ground = pg.Surface((W, H)); self.ground.fill((28,62,88))
        for _ in range(45):   # islands, kept off the seam so the tile wraps cleanly
            x, y, r = random.randrange(W), random.randrange(70, H-70), random.randrange(15, 55)
            pg.draw.ellipse(self.ground, (90,100,75), (x-r-4, y-r//2-4, 2*r+8, r+8))
            pg.draw.ellipse(self.ground, (50,85,55), (x-r, y-r//2, 2*r, r))
        self.cloud = pg.Surface((220, 110), pg.SRCALPHA)
        for _ in range(28):
            pg.draw.circle(self.cloud, (235,240,250,22), (random.randrange(45,175), random.randrange(40,70)), random.randrange(18,40))
        self.y = 0
        self.clouds = [[random.randrange(-100, W), random.randrange(H), random.uniform(90,190)] for _ in range(7)]
    def update(self, dt):
        self.y = (self.y + 45*dt) % H
        for c in self.clouds:
            c[1] += c[2]*dt
            if c[1] > H: c[0], c[1] = random.randrange(-100, W), -110
    def draw(self, s):
        s.blit(self.ground, (0, self.y)); s.blit(self.ground, (0, self.y-H))
        for x, y, _ in self.clouds: s.blit(self.cloud, (x, y))
