"""Independent legal move generator, plus mirror and fixed point checks."""
import chess
from pathlib import Path
from collections import Counter
T = Path("site/kpk.bin").read_bytes()
assert Counter(T) == {0:108788, 1:222564, 255:61864}
def value(p,w,b,t):
    return T[((p-8)*4096+w*64+b)*2+t]
def child(board,move):
    board.push(move)
    try:
        if board.is_checkmate(): return True
        if board.is_stalemate() or board.is_insufficient_material(): return False
        if move.promotion:
            return not any(board.is_capture(m) for m in board.legal_moves)
        return bool(value(board.pawns.bit_length()-1,board.king(True),board.king(False),int(not board.turn)))
    finally:
        board.pop()
board=chess.Board(None)
for idx,out in enumerate(T):
    p,w,b,t=8+idx//8192,(idx//128)%64,(idx//2)%64,idx%2
    assert out==value(p^7,w^7,b^7,t)
    if len({p,w,b})<3:
        assert out==255
        continue
    board.clear()
    board.turn=not t
    for s,k,c in [(p,1,True),(w,6,True),(b,6,False)]:
        board.set_piece_at(s,chess.Piece(k,c))
    assert board.is_valid()==(out!=255),(idx,board.fen())
    if out==255: continue
    moves=list(board.legal_moves)
    expected=(any if not t else all)(child(board,m) for m in moves) if moves else board.is_checkmate()
    assert expected==out,(idx,board.fen(),out)
print("All 393,216 cells passed move, legality and mirror checks")
