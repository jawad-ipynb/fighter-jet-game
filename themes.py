import random, pygame as pg
from settings import W, H, load, save
from art import jet
from game import Game

# sea/ground, coast, land, cloud, player jet
THEMES = {
    "Ocean":  ((28,62,88),   (90,100,75),   (50,85,55),    (235,240,250), (110,125,140)),
    "Desert": ((176,137,88), (196,160,108), (140,105,70),  (245,225,190), (150,135,100)),
    "Sunset": ((105,55,85),  (190,100,75),  (70,40,60),    (255,170,130), (175,175,190)),
    "Night":  ((8,14,32),    (45,55,75),    (18,28,45),    (110,125,170), (75,90,120)),
    "Arctic": ((95,140,170), (190,210,220), (240,245,250), (255,255,255), (80,95,110)),
}

class ThemedGame(Game):
    def __init__(self):
        self.history = load("history.json", {"games": 0, "bosses": 0, "best": 0, "choice": "Auto"})
        self.theme = None
        super().__init__()

    def earned(self):
        """The theme picked for you from your play history."""
        h = self.history
        best = max(h["best"], *self.best.values())
        if h["bosses"] >= 3: return "Night"
        if best >= 10000: return "Sunset"
        if h["games"] >= 5: return "Arctic"
        if best >= 3000: return "Desert"
        return "Ocean"

    def apply_theme(self):
        choice = self.history["choice"]
        name = choice if choice in THEMES else self.earned()
        sea, coast, land, cloud, body = THEMES[name]
        self.player.img = jet(84, body)
        if name == self.theme: return
        self.theme = name
        g = self.bg.ground
        g.fill(sea)
        for _ in range(45):
            x, y, r = random.randrange(W), random.randrange(70, H-70), random.randrange(15, 55)
            pg.draw.ellipse(g, coast, (x-r-4, y-r//2-4, 2*r+8, r+8))
            pg.draw.ellipse(g, land, (x-r, y-r//2, 2*r, r))
        if name == "Night":
            for _ in range(120):   # city lights
                g.fill((255,210,110), (random.randrange(W), random.randrange(H), 2, 2))
        self.bg.cloud.fill((0,0,0,0))
        for _ in range(28):
            pg.draw.circle(self.bg.cloud, (*cloud, 22),
                (random.randrange(45,175), random.randrange(40,70)), random.randrange(18,40))

    def reset(self):
        super().reset()
        self.apply_theme()

    def hurt(self):
        before = self.state
        super().hurt()
        if before == "play" and self.state == "over":
            h = self.history
            h["games"] += 1
            h["bosses"] += self.bosses
            h["best"] = max(h["best"], self.score)
            save("history.json", h)

    def key(self, k):
        if self.state == "menu" and k == pg.K_t:
            options = ["Auto", *THEMES]
            now = self.history["choice"]
            i = options.index(now) if now in options else 0
            self.history["choice"] = options[(i+1) % len(options)]
            save("history.json", self.history)
        super().key(k)
        if self.state == "menu": self.apply_theme()

    def text(self, t, size, pos, col=(255,255,255)):
        super().text(t, size, pos, col)
        if t == "Q: quit":
            label = self.history["choice"]
            if label == "Auto": label = f"Auto ({self.theme})"
            super().text(f"T: Theme [{label}]", 38, (pos[0], pos[1]+42), (255,200,60))