import json
import random
import os
import sys

if os.path.exists("data/eval/tune_labels.json"):
    print("tune_labels.json already exists")
    sys.exit(1)

with open("data/eval/labels.json", "r") as f:
    labels = json.load(f)
    labels_fit = [label for label in labels if label["fit"] is True]
    labels_not_fit = [label for label in labels if label["fit"] is False]
    random.seed(42)
    random.shuffle(labels_fit)
    random.shuffle(labels_not_fit)
    cut_fit = round(len(labels_fit) * 2 / 3)
    cut_not_fit = round(len(labels_not_fit) * 2 / 3)
    tune_labels = labels_fit[:cut_fit] + labels_not_fit[:cut_not_fit]
    holdout_labels = labels_fit[cut_fit:] + labels_not_fit[cut_not_fit:]

with open("data/eval/tune_labels.json", "w") as f:
    json.dump(tune_labels, f)

with open("data/eval/holdout_labels.json", "w") as f:
    json.dump(holdout_labels, f)

print(f"Length of tune labels: {len(tune_labels)}, number of fit labels: {sum(1 for label in tune_labels if label['fit'])}. Length of holdout labels: {len(holdout_labels)}, number of fit labels: {sum(1 for label in holdout_labels if label['fit'])}")