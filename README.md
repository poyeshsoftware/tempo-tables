# Tempo Tables

How much is it worth to move first? There are positions where a single turn is worth 72 percentage points in backgammon, and positions in chess where you would rather give the move away.

[Open the interactive tables](https://poyeshsoftware.github.io/tempo-tables/) · [Classifier and data dictionary](benchmark/README.md) · [MIT license](LICENSE)

Tempo Tables gives coaches, players and students two small, reproducible experiments. The web page looks up generated tables locally. The Python library exposes the underlying distributions, a command line interface and streaming CSV input. The separate ONNX model is a deliberately imperfect baseline for experiments with model evaluation. No account, telemetry, GPU or game server is required.

## Try it in under a minute

Download the source release or clone the public repository. The tables are included. Python 3.10+ needs no additional packages for these commands.

```sh
git clone https://github.com/poyeshsoftware/tempo-tables.git
cd tempo-tables
python3 tempo.py race 3,0,0,0,0,0 3,0,0,0,0,0
python3 tempo.py chess e5 e4 e7
python3 tempo.py batch < examples/races.csv
python3 -m http.server 8000 --bind 127.0.0.1 --directory site
```

For the last command, open http://127.0.0.1:8000. Opening the HTML directly from disk can block table loading. For a Linux container, run `docker build -t tempo-tables .` followed by `docker run --rm --network none tempo-tables chess e5 e4 e7`. The process runs as an unprivileged user.

## Exercise 1 · Does the pip count tell the whole story?

Take a position from a game of [online backgammon on Boardgammon](https://boardgammon.com/) after both players have brought all remaining checkers home. Write down each player's six counts from nearest to farthest from that player's exit. Ignore checkers already removed. Compare two positions with 15 checkers and 50 pips each:

```python
from tempo import distribution, race
a, b = [2,3,3,3,3,1], [8,0,0,0,0,7]
r = race(a, b)
print(round(r['mean_a'], 3), round(r['mean_b'], 3))   # 7.6 9.151
print(round(r['a_first'], 4), round(r['b_first'], 4)) # 0.9192 0.775
print(round(sum(distribution(a)[:8]), 4))             # 0.8518
```

Both win probabilities refer to **A**. A wins in the A-first order when its finish time X is at most B's time Y. With B first, A needs X strictly less than Y. The difference, called tempo in the output, is the sum of the products of the two finish probabilities at matching turn numbers. This computation assumes independent dice and a fixed policy on each side.

**Check by hand.** Three checkers on the one-point finish on turn 1 with any double and turn 2 otherwise. Two such players have equal finish times with probability (1/6)² + (5/6)² = 26/36. A wins 31/36 rolling first and 5/36 rolling second.

**Input contract.** Six integers from 0 to 15 totaling 1–15 per player. The first element of distribution is the probability of finishing on turn 1. Sums are accurate to floating-point tolerance. Batch reads a,b with each comma-separated board quoted. It emits one JSON object per row, stops at the first invalid record and returns a nonzero exit code. Prior output remains valid.

## Exercise 2 · When is passing desirable?

After a game on [Chess Moment](https://boardgammon.com/chess/), look for an ending with just two kings and one pawn. Try the position with either player moving. For a black pawn, swap colors and reflect ranks with rank → 9 − rank.

```python
from tempo import endgame
print(endgame('e5','e4','e7'))  # White first draws, Black first loses
print(endgame('e6','e5','e8'))  # White wins with either side moving
print(endgame('a6','a5','a8'))  # Draw with either side moving
```

The arguments are white king, white pawn and black king. Values always describe White's outcome. Illegal means that turn cannot occur, for instance if Black is already in check before White moves. Overlap, touching kings and invalid coordinates raise ValueError. Study why the rook pawn cannot dislodge a king in the corner.

## How the answers are generated

- **Bear-off**. Start with the empty position at zero turns. For each of 54,263 nonempty home boards, enumerate the 21 unordered rolls with weights 1 or 2 out of 36. Explore both orders and four moves on doubles. Choose the child minimizing expected remaining turns, breaking exact floating-point ties by the smaller packed key. Shift and mix the child distributions. The original [single-board dataset and solver](https://www.kaggle.com/datasets/peymanghkp/backgammon-bear-off-odds-for-54263-positions) supply the reference for this two-player calculation. Different policies can change the win probability. No contact, cube action, gammons, match equity or human error is modeled.
- **Chess**. Start with no known wins. White needs one winning child. Black must have no escape into a draw. Capturing the unprotected pawn draws. Promotion evaluates rook and queen choices for capture and stalemate. Continue to a fixed point. Remaining legal states are draws. This answers win versus draw under perfect play, without history or the fifty-move rule. It gives no distance to mate.
- **Files**. Each bear.bin record contains an unsigned little-endian 32-bit key (point 1 in the lowest nibble), one length byte and that many little-endian binary64 probabilities. The chess file uses square a1=0, b1=1 through h8=63. Byte offset is 2 × ((pawn − 8) × 4096 + whiteKing × 64 + blackKing) + blackMoves. Values 0, 1 and 255 mean draw, win and illegal.

## Reproduce and inspect the errors

```sh
make data                       # C++17 and Python 3.10+
make test                       # no third-party packages
python3.12 -m venv .venv
. .venv/bin/activate
pip install -r requirements-dev.txt
python tests/check_chess.py
python tools/train.py
python examples/model.py
playwright install chromium
python tests/browser.py
```

The move checker uses python-chess to test every table cell, including mirrored positions and successor consistency. The race tests cover every board paired with another in reverse key order. This does not exhaust all possible pairs. Floating-point tie breaks may differ across compilers. Use the reference outputs and tolerance tests when porting.

The [machine learning exercise](benchmark/README.md) holds out two entire pawn files. The model reaches 97.94% accuracy and still misses both answers for the first opposition example. Always use the solved tables for instruction.

## Provenance

Poyesh Software develops the two linked games. All positions are synthetic, with no imported matches or personal data. AI assistance was used for implementation and documentation. The repository includes reproducible generators, independent move checks and error counts. Report a suspected error with the six counts or three squares, side to move, version and expected result.

## Classroom and Linux editions

[Open the interactive probability notebook](https://poyeshsoftware.github.io/tempo-tables/notebook.html) to vary the number of finishing rolls. It downloads the marimo runtime from a CDN. For a local class, run `marimo edit examples/tempo_lab.py` with the development dependencies installed. See [Linux packaging](packaging/README.md) for standalone command-line builds.

## Classroom investigation

[Open the paired-board notebook in Colab](https://colab.research.google.com/github/poyeshsoftware/tempo-tables/blob/main/examples/tempo.ipynb) or download [the Jupyter version](examples/tempo.ipynb). Run the cells in order on a CPU. Only the standard library is required. Compare 163,328 boards where either side can move legally, then use exact fractions to explain the first player's advantage in a three-checker race.

For reproducible research cite the [version 1.0.0 dataset on Zenodo](https://doi.org/10.5281/zenodo.25526647). The notebook pins the input file and verifies its SHA-256 digest before analysis.

For C++17 applications, [Tempo Race](cpp/) computes finish probabilities directly from histograms. Includes Conan and vcpkg recipes, a numerical reference test and examples.
