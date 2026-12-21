import math, random, pygame as pg
from pygame.math import Vector2 as V
from settings import *
from art import Background
from sound_manager import SoundManager
from entities import *
class Game:
    def __init__(self):
        pg.mixer.pre_init(22050, -16, 1); pg.init()
        self.screen = pg.display.set_mode((W, H), pg.SCALED | pg.RESIZABLE)
        pg.display.set_caption("Fighter Jet Combat")
        self.canvas = pg.Surface((W, H)); self.clock = pg.time.Clock()
        self.vol = load("settings.json", {"sfx": .5, "music": .3})
        self.best = load("highscore.json", {n: 0 for n in DIFF})
        self.sound, self.bg = SoundManager(self.vol), Background()
        self.fonts = {n: pg.font.Font(None, n) for n in (26, 38, 68)}
        self.diff, self.state, self.running = "Normal", "menu", True
        self.reset()
    def reset(self):
        self.player, self.mod = Player(), DIFF[self.diff]
        self.enemies, self.shots, self.ups, self.parts, self.texts = [], [], [], [], []
        self.score = self.kills = self.bosses = self.combo = 0
        self.stage, self.next_boss, self.spawn, self.form = 1, 5000, 1, 12
        self.combo_t = self.shake = self.time = 0
        self.timers, self.groups, self.boss = {}, {}, None
        self.record = self.best[self.diff]
    def text(self, t, size, pos, col=(255,255,255)):
        f = self.fonts[size]
        for c, o in (((0,0,0), 2), (col, 0)):
            img = f.render(str(t), True, c)
            self.canvas.blit(img, img.get_rect(center=(pos[0]+o, pos[1]+o)))
    def popup(self, t, pos, col=(255,230,90)): self.texts.append([t, V(pos), 1.0, col])
    def add(self, pts, pos, label=""):
        pts *= 2 if "2X" in self.timers else 1
        self.score += pts; self.popup(f"{label}+{pts}", pos)
    def boom(self, pos, n=25):
        for _ in range(min(n, 500-len(self.parts))):
            col = random.choice([(255,220,90),(255,130,30),(220,60,20),(90,90,90)])
            self.parts.append(Particle(pos, col, 220, random.randint(4,11), random.uniform(.3,.9)))
        self.sound.play("boom")
    def enemy_fire(self, pos, angle, missile=False, aim=False):
        d = self.player.pos-pos if aim else V(0, 1)
        d = d.normalize() if d else V(0, 1)
        self.shots.append(Shot(pos+V(0,30), d.rotate(angle)*(230 if missile else 280)*self.mod[0], False, missile=missile))
        self.sound.play("enemy")
    def fire(self, keys):
        p = self.player
        if keys[pg.K_SPACE] and p.cool <= 0:
            p.cool = .08 if "RAPID" in self.timers else .17
            angles = (-12,0,12) if "WEAPON" in self.timers else (0,)
            for a in angles: self.shots.append(Shot(p.pos+V(0,-40), V(0,-760).rotate(a), True))
            self.parts.append(Particle(p.pos+V(0,-44), (255,240,150), 30, 9, .06)); self.sound.play("shot")
        if keys[pg.K_x] and p.mcool <= 0:
            p.mcool = 1.2
            for dx in (-32, 32): self.shots.append(Shot(p.pos+V(dx,0), (dx*4,-420), True, 5, True))
            self.sound.play("missile")
    def hurt(self):
        p = self.player
        if p.inv > 0 or "SHIELD" in self.timers: return
        p.lives -= 1; p.inv = 2.2; self.shake = .5; self.combo = 0; self.boom(p.pos, 30); self.sound.play("hit")
        if p.lives <= 0:
            self.state = "over"; self.sound.play("over")
            self.best[self.diff] = max(self.score, self.record); save("highscore.json", self.best)
    def damage(self, e, dmg):
        if e.dead or e.pos.y < 0: return
        e.hp -= dmg
        if e.hp > 0: return
        e.dead = True; self.kills += 1
        self.combo = self.combo+1 if self.combo_t > 0 else 1; self.combo_t = 2.5
        mult = 5 if self.combo >= 15 else 3 if self.combo >= 8 else 2 if self.combo >= 3 else 1
        self.add(e.points*mult, e.pos, f"x{mult} " if mult > 1 else "")
        self.boom(e.pos, 25 if e.r < 40 else 90)
        if e.r > 40: self.shake = .4
        if self.combo % 10 == 0: self.popup(f"{self.combo} KILL STREAK!", (W/2, H/2))
        if e.group is not None:
            self.groups[e.group] -= 1
            if not self.groups[e.group]: self.add(1000, (W/2, 250), "FORMATION CLEARED ")
        if e is self.boss:
            self.boss = None; self.bosses += 1; self.stage += 1; self.next_boss = self.score+8000*self.stage
            self.popup(f"STAGE {self.stage}", (W/2, H/2)); self.ups.append(PowerUp(e.pos))
            self.shots = [s for s in self.shots if s.friendly]
        elif random.random() < self.mod[3] or e.kind == "bomber": self.ups.append(PowerUp(e.pos))
    def collect(self, u):
        u.dead = True; self.sound.play("power"); self.popup(u.kind, u.pos, PowerUp.KINDS[u.kind])
        if u.kind == "LIFE": self.player.lives = min(3, self.player.lives+1)
        elif u.kind == "MEGA": self.shots.append(Shot(self.player.pos, (0,-450), True, 30, True, True))
        else: self.timers[u.kind] = 8
    def spawner(self, dt):
        if not self.boss and self.score >= self.next_boss:
            self.boss = Boss(self.mod, self.stage); self.enemies.append(self.boss)
            self.popup("WARNING: BOSS INBOUND", (W/2, 300), (255,80,80)); self.sound.play("boss")
        if self.boss: return
        self.spawn -= dt; self.form -= dt
        if self.spawn <= 0 and len(self.enemies) < 9:
            self.spawn = max(.45, 1.3-.1*self.stage-self.time/600)/self.mod[0]
            n = min(5, 2+self.stage+int(self.time/40))
            kind = random.choices(list(ENEMY)[:n], [45,25,18,9,3][:n])[0]
            self.enemies.append(Enemy(kind, random.randint(60, W-60), self.mod, self.stage))
        if self.form <= 0:
            self.form = 18; g = len(self.groups); self.groups[g] = 5; x = random.randint(180, W-180)
            for i in range(-2, 3):
                self.enemies.append(Enemy("basic", x+i*70, self.mod, self.stage, -60-(2-abs(i))*50, g))
    def update(self, dt):
        self.bg.update(dt)
        if self.state != "play": return
        p, keys = self.player, pg.key.get_pressed()
        self.time += dt; self.combo_t -= dt; self.shake -= dt
        self.timers = {k: v-dt for k, v in self.timers.items() if v > dt}
        p.update(dt, keys); self.fire(keys); self.spawner(dt)
        for e in self.enemies:
            e.update(dt, self)
            d = e.pos.distance_to(p.pos)
            if d < e.r+p.r:
                e.close = False
                self.hurt()
                if e is not self.boss: e.dead = True; self.boom(e.pos)
            elif d < e.r+p.r+25 and p.inv <= 0: e.close = True
            if e.close and e.pos.y > p.pos.y+30 and not e.dead: e.close = False; self.near()
        targets = [e for e in self.enemies if not e.dead and e.pos.y > 0]
        for s in self.shots:
            s.update(dt, targets)
            if s.missile and len(self.parts) < 500: self.parts.append(Particle(s.pos, (150,150,150), 15, 5, .35))
            if s.friendly:
                for e in targets:
                    if not e.dead and s.pos.distance_to(e.pos) < e.r+s.r:
                        s.dead = True
                        if s.mega:
                            self.boom(s.pos, 80); self.shake = .4
                            for o in targets:
                                if o.pos.distance_to(s.pos) < 180: self.damage(o, s.dmg)
                        else: self.damage(e, s.dmg)
                        break
            else:
                d = s.pos.distance_to(p.pos)
                if d < s.r+p.r: s.dead = True; self.hurt()
                elif d < s.r+p.r+24 and p.inv <= 0: s.close = True
                if s.close and not s.dead and s.pos.y > p.pos.y+25: s.close = False; self.near()
        for u in self.ups:
            u.update(dt)
            if u.pos.distance_to(p.pos) < 38: self.collect(u)
        for x in self.parts: x.update(dt)
        for t in self.texts: t[1].y -= 40*dt; t[2] -= dt
        self.enemies = [e for e in self.enemies if not e.dead]
        self.shots = [s for s in self.shots if not s.dead]
        self.ups = [u for u in self.ups if not u.dead]
        self.parts = [x for x in self.parts if x.life > 0]
        self.texts = [t for t in self.texts if t[2] > 0]
    def near(self):
        self.add(50, self.player.pos-V(0,50), "NEAR MISS! "); self.sound.play("near")
        self.parts += [Particle(self.player.pos, (170,230,255), 260, 5, .4) for _ in range(12)]
    def draw(self):
        c, p = self.canvas, self.player
        self.bg.draw(c)
        if self.state == "menu":
            c.blit(pg.transform.smoothscale(p.img, (220,220)), (190, 180))
            self.text("FIGHTER JET COMBAT", 68, (W/2,110), (255,200,60))
            for i, t in enumerate(["ENTER: Start", f"1 Easy  2 Normal  3 Hard  [{self.diff}]",
                    f"Best: {self.best[self.diff]}", "Move: Arrows / WASD", "SPACE: guns   X: missiles   P/ESC: pause",
                    "M: mute   -/+: effects   [ ]: music", "Q: quit"]):
                self.text(t, 38, (W/2, 450+i*44))
        else:
            for u in self.ups:
                pg.draw.circle(c, PowerUp.KINDS[u.kind], u.pos, 21+3*math.sin(self.time*8))
                pg.draw.circle(c, (255,255,255), u.pos, 17, 2); self.text(u.kind, 26, u.pos)
            for x in self.parts: x.draw(c)
            for e in self.enemies:
                c.blit(e.img, e.img.get_rect(center=e.pos))
                if e.max > 1 and e is not self.boss:
                    pg.draw.rect(c, (90,0,0), (e.pos.x-30, e.pos.y-e.r-10, 60, 5))
                    pg.draw.rect(c, (80,230,80), (e.pos.x-30, e.pos.y-e.r-10, 60*max(0,e.hp)/e.max, 5))
            for s in self.shots: s.draw(c)
            if p.inv <= 0 or int(p.inv*12) % 2:
                f = random.randint(12, 26)
                for dx in (-4, 4):
                    pg.draw.polygon(c, (255,140,30), [(p.pos.x+dx-4,p.pos.y+32),(p.pos.x+dx+4,p.pos.y+32),(p.pos.x+dx,p.pos.y+32+f)])
                c.blit(p.img, p.img.get_rect(center=p.pos))
            if "SHIELD" in self.timers: pg.draw.circle(c, (80,190,255), p.pos, 52, 3)
            for t, pos, _, col in self.texts: self.text(t, 26, pos, col)
            self.text(f"SCORE {self.score}", 38, (100,22))
            self.text(f"BEST {max(self.score,self.record)}", 26, (W/2,20))
            self.text(f"STAGE {self.stage}", 26, (W/2,42))
            for i in range(p.lives): c.blit(pg.transform.smoothscale(p.img, (34,34)), (W-40-i*38, 8))
            for i, (k, v) in enumerate(self.timers.items()): self.text(f"{k} {v:.0f}s", 26, (60, 60+i*22), PowerUp.KINDS[k])
            if self.boss:
                pg.draw.rect(c, (60,0,0), (100,62,400,14))
                pg.draw.rect(c, (230,50,50), (100,62,400*max(0,self.boss.hp)/self.boss.max,14))
            if self.state == "pause":
                for i, t in enumerate(["PAUSED", "P: Resume", "R: Restart", "Q: Main menu", "M, -/+, [ ]: sound"]):
                    self.text(t, 68 if i == 0 else 38, (W/2, 280+i*55))
            if self.state == "over":
                diff = self.score-self.record
                for i, t in enumerate(["GAME OVER", f"Score: {self.score}", f"Previous best: {self.record}",
                        "NEW PERSONAL BEST!" if diff > 0 else f"{-diff} short of your best",
                        f"Enemies: {self.kills}   Bosses: {self.bosses}", "ENTER: Fly again    Q: Menu"]):
                    self.text(t, 68 if i == 0 else 38, (W/2, 250+i*60))
        o = (random.randint(-7,7), random.randint(-7,7)) if self.shake > 0 and self.state == "play" else (0,0)
        self.screen.fill((0,0,0)); self.screen.blit(c, o); pg.display.flip()
    def key(self, k):
        if k in (pg.K_m, pg.K_MINUS, pg.K_EQUALS, pg.K_LEFTBRACKET, pg.K_RIGHTBRACKET):
            if k == pg.K_m: self.sound.muted = not self.sound.muted
            else:
                n = "sfx" if k in (pg.K_MINUS, pg.K_EQUALS) else "music"
                step = .1 if k in (pg.K_EQUALS, pg.K_RIGHTBRACKET) else -.1
                self.vol[n] = round(max(0, min(1, self.vol[n]+step)), 1)
                setattr(self.sound, n, self.vol[n]); save("settings.json", self.vol)
            self.sound.apply()
        elif self.state == "menu":
            if k in (pg.K_1, pg.K_2, pg.K_3): self.diff = list(DIFF)[k-pg.K_1]
            if k == pg.K_RETURN: self.reset(); self.state = "play"
            if k == pg.K_q: self.running = False
        elif self.state == "over":
            if k == pg.K_RETURN: self.reset(); self.state = "play"
            if k == pg.K_q: self.state = "menu"
        elif k in (pg.K_p, pg.K_ESCAPE): self.state = "pause" if self.state == "play" else "play"
        elif self.state == "pause":
            if k == pg.K_r: self.reset(); self.state = "play"
            if k == pg.K_q: self.state = "menu"
    def step(self, dt):
        for e in pg.event.get():
            if e.type == pg.QUIT: self.running = False
            elif e.type == pg.KEYDOWN: self.key(e.key)
            elif e.type == pg.WINDOWFOCUSLOST and self.state == "play": self.state = "pause"
        self.update(dt); self.draw()
    def run(self):
        while self.running: self.step(min(.05, self.clock.tick(FPS)/1000))
        pg.quit()
