import math, random, pygame as pg
from pygame.math import Vector2 as V
from settings import *
from art import jet
class Player:
    def __init__(self):
        self.img = jet(84, (110,125,140)); self.pos = V(W/2, H-90)
        self.lives, self.inv, self.cool, self.mcool, self.r = 3, 2, 0, 0, 17
    def update(self, dt, keys):
        d = V((keys[pg.K_RIGHT] or keys[pg.K_d]) - (keys[pg.K_LEFT] or keys[pg.K_a]),
              (keys[pg.K_DOWN] or keys[pg.K_s]) - (keys[pg.K_UP] or keys[pg.K_w]))
        if d: self.pos += d.normalize()*370*dt
        self.pos.x = max(42, min(W-42, self.pos.x)); self.pos.y = max(100, min(H-55, self.pos.y))
        self.inv -= dt; self.cool -= dt; self.mcool -= dt
class Shot:
    def __init__(self, pos, vel, friendly, dmg=1, missile=False, mega=False):
        self.pos, self.vel, self.friendly, self.dmg = V(pos), V(vel), friendly, dmg
        self.missile, self.mega, self.close, self.dead = missile, mega, False, False
        self.r = 14 if mega else 7 if missile else 5
    def update(self, dt, targets):
        if self.missile and self.friendly and targets:
            t = min(targets, key=lambda e: e.pos.distance_squared_to(self.pos))
            want = t.pos - self.pos
            if want: self.vel = self.vel.lerp(want.normalize()*620, min(1, 5*dt))
        self.pos += self.vel*dt
        if not (-40 < self.pos.x < W+40 and -60 < self.pos.y < H+60): self.dead = True
    def draw(self, s):
        c = (255,235,120) if self.friendly else (255,90,70)
        if self.missile:
            d = self.vel.normalize() if self.vel else V(0,-1)
            pg.draw.line(s, (255,150,40), self.pos-d*26, self.pos-d*10, self.r)
            pg.draw.line(s, (225,225,230), self.pos-d*10, self.pos+d*10, self.r)
        else:
            pg.draw.circle(s, c, self.pos, self.r); pg.draw.circle(s, (255,255,255), self.pos, 2)
class Enemy:
    def __init__(self, kind, x, mod, stage, y=-70, group=None):
        hp, speed, self.points, size, self.r, col = ENEMY[kind]
        self.kind, self.group, self.pos, self.t = kind, group, V(x, y), random.random()*6
        self.hp = self.max = max(1, round(hp*mod[2]))
        self.speed = speed*mod[0]*(1+.07*(stage-1)); self.rate = mod[1]*(1+.08*(stage-1))
        self.img = jet(size, col, True, kind == "bomber")
        self.cool, self.dead, self.close = random.uniform(.8, 2), False, False
    def update(self, dt, game):
        self.t += dt; self.pos.y += self.speed*dt
        if self.kind == "fast": self.pos.x += math.sin(self.t*3)*190*dt
        if self.kind == "advanced": self.pos.x += (math.sin(self.t*1.3)+math.sin(self.t*2.9))*100*dt
        self.pos.x = max(30, min(W-30, self.pos.x))
        self.cool -= dt*self.rate
        if self.kind in ("advanced","armored","bomber") and self.cool <= 0 and 0 < self.pos.y < H*.55:
            self.cool = 2.2
            for a in ((-25,0,25) if self.kind == "bomber" else (0,)):
                game.enemy_fire(self.pos, a)
            if self.kind == "bomber": game.enemy_fire(self.pos, 0, True)
        if self.pos.y > H+90: self.dead = True
class Boss(Enemy):
    def __init__(self, mod, stage):
        super().__init__("bomber", W/2, mod, stage, -160)
        self.kind, self.img, self.r = "boss", jet(280, (95,45,55), True, True), 85
        self.hp = self.max = round((130+60*stage)*mod[2]); self.points = 5000*stage
        self.wave = 0
    def update(self, dt, game):
        self.t += dt
        if self.pos.y < 170: self.pos.y += 90*dt; return
        self.pos.x = W/2 + math.sin(self.t*.6)*190
        self.cool -= dt*self.rate
        if self.cool <= 0:
            self.cool = 1.5; self.wave += 1; p = self.wave % 3
            if p == 0:
                for a in range(-60, 61, 30): game.enemy_fire(self.pos, a)
            elif p == 1:
                for a in (-12, 0, 12): game.enemy_fire(self.pos, a, aim=True)
            else:
                for dx in (-90, 90): game.enemy_fire(self.pos+V(dx,0), 0, True)
class PowerUp:
    KINDS = {"2X":(255,200,0), "RAPID":(255,110,0), "MEGA":(230,50,60), "SHIELD":(60,170,255),
             "LIFE":(80,220,100), "WEAPON":(190,90,255)}
    def __init__(self, pos):
        self.pos, self.kind, self.dead = V(pos), random.choice(list(self.KINDS)), False
    def update(self, dt):
        self.pos.y += 110*dt; self.dead = self.pos.y > H+30
class Particle:
    def __init__(self, pos, col, speed, size, life):
        a = random.uniform(0, 6.283)
        self.pos, self.vel = V(pos), V(math.cos(a), math.sin(a))*random.uniform(0, speed)
        self.col, self.size, self.life, self.max = col, size, life, life
    def update(self, dt):
        self.pos += self.vel*dt; self.life -= dt
    def draw(self, s):
        pg.draw.circle(s, self.col, self.pos, max(1, self.size*self.life/self.max))
