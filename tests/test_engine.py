import pytest
from engine import *

def test_walk():
    p=synthetic(12)
    d,s=simulate(p,planted=True)
    assert len(s)==120 and len(d)==504 and (s.q>=s.p-1e-12).all()
    assert len(s.query("decision=='selected' and source=='planted'"))>=6
    assert d.turnover.sum()>0 and (d.next_side.iloc[62::63]==0).all()
    assert (d.net<=d.gross+1e-14).all()
    assert np.allclose(d.net,(1+d.gross)*(1-.0005*d.turnover)-1)
    assert (d.gross.iloc[::63]==0).all()
    p.iloc[411:]*=1.01
    pd.testing.assert_frame_equal(d.iloc[:159],simulate(p)[0].iloc[:159])

