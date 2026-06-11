# Fixture: uses stdlib random with no seed.
# reprolint should report R001 for random.
import random

values = [random.random() for _ in range(10)]
choice = random.choice(values)
