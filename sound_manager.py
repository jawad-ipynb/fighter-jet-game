import array, math, random, pygame as pg
class SoundManager:
    def __init__(self, volume):
        self.sfx, self.music, self.muted, self.s = volume["sfx"], volume["music"], False, {}
        try:
            if not pg.mixer.get_init(): pg.mixer.init(22050, -16, 1)
            self.rate, _, self.ch = pg.mixer.get_init()
        except pg.error: return
        for name, f0, f1, t, noise in [("shot",700,200,.07,.2), ("enemy",300,150,.1,.1), ("missile",150,600,.35,.5),
                ("boom",110,30,.5,.8), ("hit",200,60,.3,.5), ("power",400,1200,.3,0), ("near",900,1400,.15,0),
                ("boss",220,210,1.2,.1), ("over",400,80,1.2,0)]:
            self.s[name] = self.make(f0, f1, t, noise)
        notes = [55,55,65,55,73,55,65,49]
        raw = b"".join(self.make(n*2, n*2, .25, .03).get_raw() for n in notes)
        self.loop = pg.mixer.Sound(buffer=raw); self.loop.play(-1); self.apply()
    def make(self, f0, f1, t, noise):
        a, ph, n = array.array("h"), 0, int(self.rate*t)
        for i in range(n):
            k = i/n; ph += 2*math.pi*(f0+(f1-f0)*k)/self.rate
            v = int(9000*(1-k)*((1-noise)*math.sin(ph) + noise*random.uniform(-1,1)))
            a.extend([v]*self.ch)
        return pg.mixer.Sound(buffer=a.tobytes())
    def apply(self):
        if self.s:
            self.loop.set_volume(0 if self.muted else self.music)
            for x in self.s.values(): x.set_volume(0 if self.muted else self.sfx)
    def play(self, name):
        if name in self.s: self.s[name].play()
