"""Blood sprites (light grey, tinted in game): python3 tools/tex_particles.py"""
import numpy as np
from PIL import Image
OUT = 'src/main/resources/assets/reevil/textures/particle/'

def save(name, height, alpha):
    gy, gx = np.gradient(height); shade = np.clip(0.80 - 1.6 * gx - 1.6 * gy + 0.25 * height, 0.45, 1.0)   # lit from the upper left, wet rim
    a = np.zeros(height.shape + (4,), np.uint8); a[..., :3] = (shade * 255)[..., None]; a[..., 3] = np.clip(alpha, 0, 1) * 255
    Image.fromarray(a).save(OUT + name + '.png')

def blobs(n, items):
    y, x = np.mgrid[0:n, 0:n] / (n - 1) * 2 - 1; f = np.zeros((n, n))
    for cx, cy, r in items: f += np.clip(1 - ((x - cx) ** 2 + (y - cy) ** 2) / (r * r * 2.2), 0, None) ** 2
    return f

for i in range(2):
    f = blobs(16, [(0, 0.12, 0.45), (0, -0.25 - 0.2 * i, 0.26)]); save(f'blood_drop_{i}', np.clip(f, 0, 1.2) / 1.2, (f - 0.12) * 6)
for i in range(4):
    r = np.random.default_rng(40 + i); items = [(r.normal(0, .10), r.normal(0, .10), r.uniform(.22, .32)) for _ in range(4)]
    for _ in range(11):   # rays and satellites
        a = r.uniform(0, 6.283); d = r.uniform(.35, .80); s = r.uniform(.035, .10) * (1.25 - d); items += [(np.cos(a) * d * t, np.sin(a) * d * t, s * (1.5 - .5 * t)) for t in (.55, .75, 1)]
    f = blobs(64, items); save(f'blood_splat_{i}', np.clip(f, 0, 1.5) / 1.5, (f - 0.10) * 5)
