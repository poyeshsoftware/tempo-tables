# Can a small tree learn opposition?

A reproducible supervised learning exercise in chess endgames. Given a white king, a white pawn, a black king and the side to move, predict a White win (1) or draw (0) under perfect play. The dataset enumerates the legal states of this ending. There are no human games, names, ratings, engine evaluations or scraped records.

## A counterexample worth trying

Set the white king on e5, the white pawn on e4 and the black king on e7. Black to move loses the opposition and White can win. White to move draws. The fitted tree gets **both** wrong. This example is from the training files and illustrates a failure even inside the training distribution. Compare the model with the reference from the repository root:

```sh
python examples/model.py
# White moves: win leaf win fraction 0.571
# Black moves: draw leaf win fraction 0.333
python tempo.py chess e5 e4 e7
# {"white_first": "draw", "black_first": "win"}
```

Use the exact table when teaching a particular position. Use the classifier to study the gap between aggregate accuracy and tactical correctness. A leaf fraction describes the training examples in that leaf. It is not a forecast of the result between human players.

## Data card

**positions.csv.gz** is UTF-8 comma-separated text with one header and 331,352 rows. Load directly with pandas or stream with gzip. Each row represents one legal side-to-move state. Legal means no overlap, no adjacent kings and no black king already in check on White's turn. Pawns occupy ranks 2 through 7. Legality is local and does not reconstruct a game history. The pawn moves toward rank 8. The 50-move limit, time controls and repetition history are outside scope. Cycles without a forced win count as draws.

| Field in input order | Encoding |
|---|---|
| pawn_file, pawn_rank | a=0 through h=7, rank 1=0 through 8=7. Pawn ranks are 1–6. |
| white_file, white_rank | White king coordinates in the same system |
| black_file, black_rank | Black king coordinates |
| black_moves | 1 if Black moves next, 0 otherwise |
| kings_distance | Maximum absolute coordinate difference between the kings |
| white_to_pawn, black_to_pawn | Same distance from each king to the pawn |
| white_to_goal, black_to_goal | Same distance to the promotion square on the pawn file |
| rook_pawn | 1 for files a or h |
| win | Target only. 222,564 wins and 108,788 draws |

No IDs or solver output belong in the 13 input fields. Distances ignore obstructions. Positions have equal weight, so rare practical configurations may be overrepresented.

## A split that keeps reflections together

Hold out pawn files c and f (indices 2 and 5). This keeps horizontal mirror pairs and both turns of a position in the same partition. The training set contains 248,636 positions. The test set contains 82,716 positions and excludes rook pawns. Do not extrapolate its score to rook pawns, other material, or actual games. Neighboring positions remain correlated. For a harder experiment hold out a and h together.

```python
import csv, gzip
from collections import Counter
with gzip.open('benchmark/positions.csv.gz','rt') as f:
    rows = csv.DictReader(f)
    counts = Counter((int(r['pawn_file']) in (2,5),int(r['win'])) for r in rows)
assert counts[True,0] == 27254 and counts[True,1] == 55462
```

## Model card

**pawn-race.onnx** is a scikit-learn decision tree with maximum depth 14, minimum leaf size 15 and seed 37. ONNX opset 17, CPU inference, float32 input of shape N × 13. Output 0 gives the predicted class. Output 1 gives N × 2 fractions in draw, win order. See [the complete inference script](../examples/model.py).

| Held-out measure | Result |
|---|---:|
| Always predict win | 67.05% |
| Decision tree accuracy | 97.94% |
| Balanced accuracy | 97.59% |
| Brier score | 0.01358 |
| Draws mislabeled wins | 931 |
| Wins mislabeled draws | 775 |

The training script checks every ONNX prediction against scikit-learn and requires the maximum probability difference to be below 0.000001. See metrics.json for raw counts split by turn. Rebuild with the commands in the [project guide](../README.md). Code, generated data and model are MIT licensed. No signup or hosted inference is needed.

## Reusing the benchmark through OpenML

[OpenML dataset 48589](https://www.openml.org/d/48589) contains the same rows as the compressed CSV. To preserve the paired-file test split with scikit-learn, select the two held-out files explicitly. The ARFF target is categorical. Convert it before comparing predictions with integer labels.

```python
from sklearn.datasets import fetch_openml
data = fetch_openml(data_id=48589, as_frame=True)
X, y = data.data, data.target.astype(int)
holdout = X["pawn_file"].isin([2, 5])
assert holdout.sum() == 82716
print(y[~holdout].value_counts())
print(y[holdout].value_counts())
```

This downloads a public dataset and caches it locally. Keep both mirror files in the holdout during model selection. Use the other six files for any tuning.
