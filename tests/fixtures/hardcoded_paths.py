# Fixture: multiple hardcoded absolute paths.
# reprolint should report R002 for each one.
import pandas as pd

DATA_DIR = "/home/adia/datasets/imagenet"
MODEL_PATH = "/Users/john/experiments/run1/model.pt"
RESULTS = "~/results/output.csv"
TEMP = "/tmp/scratch"
WINDOWS_PATH = "C:\\Users\\adia\\data\\train.csv"

df = pd.read_csv(DATA_DIR + "/labels.csv")
