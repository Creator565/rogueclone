import random

from perlin_noise import PerlinNoise


noise=PerlinNoise()
vals = [noise((random.randint(0, 132)*0.05, random.randint(0, 48)*0.05)) for _ in range(100_000)]
print(min(vals), max(vals))
