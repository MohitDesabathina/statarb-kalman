import pandas as pd
import numpy as np
import pytest
from engine import simulate, synthetic
from trades import closed_trades

def test_compounds_and_closes():
    daily,_ = simulate(synthetic(12),stop=1)
    trades = closed_trades(daily)
    assert len(trades)>0 and (trades.Sessions==1).all()
    assert set(trades.Reason)<={"Mean crossing","Time limit","Window end"}
    for col in ["Net","Gross"]:
        assert np.prod(1+trades[col])==pytest.approx(np.prod(1+daily[col.lower()]))
    assert (trades["Cost drag"]>=0).all()
    assert (trades["Worst path"]<=0).all()

def test_fees_and_incomplete_trades():
    rows=pd.DataFrame(dict(pair=["A/B"]*2,next_side=[-1,0],exit_reason=["","Window end"],
                           gross=[0,.02],net=[-.001,.01898]))
    t=closed_trades(rows).iloc[0]
    assert t.Net==pytest.approx(.999*1.01898-1)
    assert t["Worst path"]==pytest.approx(-.001)
    with pytest.raises(ValueError):
        closed_trades(rows.iloc[:1])
    assert closed_trades(rows.iloc[1:]).empty
