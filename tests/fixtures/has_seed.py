# Fixture: imports numpy and torch and sets seeds correctly.
# reprolint should report no issues.
import numpy as np
import torch

np.random.seed(42)
torch.manual_seed(42)
torch.cuda.manual_seed_all(42)

X = np.random.randn(100, 10)
y = np.random.randint(0, 2, size=100)

model = torch.nn.Linear(10, 1)
output = model(torch.tensor(X, dtype=torch.float32))
