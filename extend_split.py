import json
import random

with open("data/eval/labels_new.json", "r", encoding="utf-8") as f:
    new_labels = json.load(f)
with open("data/eval/tune_labels.json", "r", encoding="utf-8") as f:
    tune = json.load(f)
with open("data/eval/holdout_labels.json", "r", encoding="utf-8") as f:
    holdout = json.load(f)

existing_ids = {label["id"] for label in tune + holdout}
new_labels = [label for label in new_labels if label["id"] not in existing_ids]
fit = [label for label in new_labels if label["fit"]]
not_fit = [label for label in new_labels if not label["fit"]]
rng = random.Random(42)
rng.shuffle(fit)
rng.shuffle(not_fit)
cut_fit = round(len(fit) * 2 / 3)
cut_not_fit = round(len(not_fit) * 2 / 3)
tune += fit[:cut_fit] + not_fit[:cut_not_fit]
holdout += fit[cut_fit:] + not_fit[cut_not_fit:]

with open("data/eval/tune_labels.json", "w", encoding="utf-8") as f:
    json.dump(tune, f, indent=2)
with open("data/eval/holdout_labels.json", "w", encoding="utf-8") as f:
    json.dump(holdout, f, indent=2)

print("added", len(new_labels), "new labels")
print("tune:", len(tune), "jobs,", sum(l["fit"] for l in tune), "fit")
print("holdout:", len(holdout), "jobs,", sum(l["fit"] for l in holdout), "fit")
