"""Audit completed positions from execution-day returns, including both fee edges."""
import numpy as np
import pandas as pd

COLUMNS = ["Pair", "Direction", "Entry", "Exit", "Sessions", "Reason", "Gross", "Net", "Cost drag", "Worst path"]

def closed_trades(daily):
    rows = []
    start = None
    side = 0
    for j, row in enumerate(daily.itertuples()):
        if start is None and row.next_side:
            start, side, pair = j, row.next_side, row.pair
        if start is None:
            continue
        if row.pair != pair or row.next_side not in (side, 0):
            raise ValueError("Close the position before changing direction or pair")
        if not row.next_side:
            block = daily.iloc[start:j+1]
            net_path = np.cumprod(1 + block.net.to_numpy())
            gross = np.prod(1 + block.gross.to_numpy()) - 1
            net = net_path[-1] - 1
            rows.append([pair, "Long spread" if side > 0 else "Short spread",
                         block.index[0], row.Index, j-start, row.exit_reason, gross,
                         net, gross-net, min(0., float(net_path.min()-1))])
            start = None
    if start is not None:
        raise ValueError("Unclosed position at sample end")
    return pd.DataFrame(rows, columns=COLUMNS)
