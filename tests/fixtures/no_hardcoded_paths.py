# Fixture: all paths are relative or environment-driven.
# reprolint should report no R002 issues.
import os

DATA_DIR = os.environ.get("DATA_DIR", "./data")
MODEL_PATH = "./checkpoints/model.pt"
RESULTS = "results/output.csv"
REMOTE = "s3://my-bucket/data/train.csv"
URL = "https://example.com/dataset.zip"
