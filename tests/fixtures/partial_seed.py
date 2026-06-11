# Fixture: seeds numpy but not torch.
# reprolint should report R001 for torch only.
import numpy as np
import torch

np.random.seed(42)

X = np.random.randn(100, 10)
model = torch.nn.Linear(10, 1)
