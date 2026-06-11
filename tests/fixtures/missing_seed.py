# Fixture: imports numpy and torch but sets no seeds.
# reprolint should report R001 for both libraries.
import numpy as np
import torch

X = np.random.randn(100, 10)
y = np.random.randint(0, 2, size=100)

model = torch.nn.Linear(10, 1)
output = model(torch.tensor(X, dtype=torch.float32))
