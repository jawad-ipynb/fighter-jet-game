import json, os
W, H, FPS = 600, 800, 60
ROOT = os.path.dirname(os.path.abspath(__file__))
# speed, fire rate, hp, power-up chance
DIFF = {"Easy": (.8, .6, .8, .16), "Normal": (1, 1, 1, .11), "Hard": (1.25, 1.45, 1.3, .08)}
# hp, speed, points, size, radius, colour
ENEMY = {"basic": (1, 130, 100, 64, 22, (120, 70, 60)), "fast": (1, 260, 200, 54, 18, (170, 120, 40)),
         "advanced": (3, 150, 300, 70, 24, (90, 60, 120)), "armored": (9, 90, 500, 86, 32, (70, 80, 70)),
         "bomber": (28, 55, 1200, 160, 55, (65, 70, 85))}
def load(name, default):
    try:
        with open(os.path.join(ROOT, "data", name)) as f: return {**default, **json.load(f)}
    except (OSError, ValueError, TypeError): return dict(default)
def save(name, data):
    try:
        os.makedirs(os.path.join(ROOT, "data"), exist_ok=True)
        with open(os.path.join(ROOT, "data", name), "w") as f: json.dump(data, f)
    except OSError: pass
