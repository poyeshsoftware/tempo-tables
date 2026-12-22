"""Offline lookups for two games. Python 3.10+, standard library only."""
import argparse
import json
import struct
import math
import csv
import sys
from pathlib import Path
from functools import lru_cache

SITE = Path(__file__).resolve().parent / "site"


def square(name):
    if len(name) != 2 or name[0] not in "abcdefgh" or name[1] not in "12345678":
        raise ValueError(f"Expected a square like e4, got {name!r}")
    return ord(name[0])-97 + 8*(int(name[1])-1)


@lru_cache(maxsize=1)
def _chess():
    return (SITE / "kpk.bin").read_bytes()


def endgame(white, pawn, black):
    """Return wins/draws for White (the pawn side) with each possible first mover."""
    w, p, b = map(square, (white, pawn, black))
    if not 8 <= p < 56:
        raise ValueError("Pawn must occupy rank 2 through 7")
    i = 2*((p-8)*4096 + w*64 + b)
    text = {0:"draw", 1:"win", 255:"illegal"}
    results = [text[v] for v in _chess()[i:i+2]]
    if results == ["illegal"]*2:
        raise ValueError("Pieces overlap or kings touch")
    return dict(zip(["white_first", "black_first"],results))


@lru_cache(maxsize=1)
def _index():
    data = (SITE / "bear.bin").read_bytes()
    offset = 0
    index = {}
    while offset < len(data):
        key, n = struct.unpack_from("<IB",data,offset)
        index[key] = (offset+5,n)
        offset += 5 + n*8
    return data,index


def distribution(counts):
    """Return probabilities at turns 1, 2, ... for one nonempty home board."""
    if len(counts)!=6 or any(type(n) is not int or n<0 for n in counts) or not 1<=sum(counts)<=15:
        raise ValueError("Use six nonnegative integer counts totaling 1 to 15")
    data,index = _index()
    offset,n = index[sum(c << (4*i) for i,c in enumerate(counts))]
    return struct.unpack_from("<"+"d"*n,data,offset)


def race(a,b):
    """A's finishing chance by roll order under independent mean-optimal play."""
    x,y = distribution(a),distribution(b)
    late = math.fsum(p*math.fsum(y[i+1:]) for i,p in enumerate(x))
    same = math.fsum(p*q for p,q in zip(x,y))
    def mean(z):
        return math.fsum(i*p for i,p in enumerate(z,1))
    return dict(a_first=min(1.,late+same), b_first=min(1.,late), tempo=same,
                mean_a=mean(x),mean_b=mean(y))


def parse(text):
    return [int(n) for n in text.split(",")]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    cmd=parser.add_subparsers(dest="command",required=True)
    k=cmd.add_parser("chess",help="white king, white pawn, black king")
    k.add_argument("squares",nargs=3)
    r=cmd.add_parser("race",help="two comma-separated boards, exit first")
    r.add_argument("boards",nargs=2)
    cmd.add_parser("batch",help="read race CSV on stdin with headers a,b")
    args=parser.parse_args()
    try:
        if args.command=="batch":
            reader=csv.DictReader(sys.stdin)
            if reader.fieldnames!=["a","b"]:
                raise ValueError("Expected header a,b")
            for row in reader:
                if None in row or not row["b"]:
                    raise ValueError(f"Malformed CSV line {reader.line_num}")
                print(json.dumps(race(parse(row["a"]),parse(row["b"]))))
        elif args.command=="chess":
            print(json.dumps(endgame(*args.squares)))
        else:
            print(json.dumps(race(*map(parse,args.boards))))
    except ValueError as exc:
        parser.error(str(exc))


if __name__=="__main__":
    main()
