"""Interactive probability notebook. No external files or ML runtime required."""
import marimo

app = marimo.App(width="medium")


@app.cell
def _():
    import marimo as mo
    return (mo,)


@app.cell
def _(mo):
    mo.md("""
    # How much can one turn change?

    Imagine each player has three checkers on the one-point. Any double finishes immediately.
    Otherwise one more roll finishes. Each player therefore has a 1/6 chance to finish
    on turn one, and a 5/6 chance to finish on turn two.

    Adjust the hypothetical chances below. The players finish independently.
    What happens when A always finishes on turn one and B never does?
    """)
    return


@app.cell
def _(mo):
    a = mo.ui.slider(0, 36, value=6, label="A · finishing rolls out of 36", show_value=True)
    b = mo.ui.slider(0, 36, value=6, label="B · finishing rolls out of 36", show_value=True)
    mo.vstack([a, b])
    return a, b


@app.cell
def _(a, b, mo):
    x, y = a.value / 36, b.value / 36
    strict = x * (1 - y)
    equal = x*y + (1-x)*(1-y)
    assert abs(strict + equal + (1-x)*y - 1) < 1e-12
    mo.hstack([mo.stat(label="A rolls first",value=f"{strict+equal:.2%}"),
               mo.stat(label="A rolls second",value=f"{strict:.2%}"),
               mo.stat(label="Equal finish times",value=f"{equal:.2%}")])
    return equal, strict, x, y


@app.cell
def _(mo, x, y):
    mo.md(f"""
    ## Where do the wins come from?

    | A finishes | B finishes | Probability | Who wins? |
    |---|---|---:|---|
    | 1 | 1 | {x*y:.2%} | First player |
    | 1 | 2 | {x*(1-y):.2%} | A |
    | 2 | 1 | {(1-x)*y:.2%} | B |
    | 2 | 2 | {(1-x)*(1-y):.2%} | First player |

    Only the diagonal changes hands when we reverse the order. The diagonal sum
    is the dot product of two probability vectors. Try the sliders at 18 each,
    then 36 each. Does having identical distributions always give a 50% first-move advantage?
    """)
    return


@app.cell
def _(mo):
    mo.md("""
    ## Try the idea on a real position

    When both sides are home in [Boardgammon](https://boardgammon.com/), copy the checker counts
    to the [full table explorer](https://poyeshsoftware.github.io/tempo-tables/).
    It supports finishing times up to 30 turns. The two-turn model above is a teaching example.

    What breaks in chess? Place White's king on e5, a white pawn on e4 and Black's king on e7.
    In this ending White can force a win only with Black to move. Look for an opposition
    example when reviewing a game in [Chess Moment](https://boardgammon.com/chess/).
    In chess the opponent changes your available moves. Independent finish times no longer apply.

    Poyesh Software develops both games. All examples here are synthetic.
    """)
    return


if __name__ == "__main__":
    app.run()
