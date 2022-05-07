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

def test_flat_and_ties():
    p=synthetic(3,319)
    p[:]=1.
    d,s=simulate(p)
    assert len(d)==63 and (d.turnover==0).all() and (s.q==1).all()
    with pytest.raises(ValueError):
        ou(np.zeros(20))

def test_filter():
    state=np.array([0.,1.])
    P=np.eye(2)
    for i in range(100):
        err,state,P=update(state,P,4,4.1,.01)
        assert np.linalg.eigvalsh(P).min()>0
        if not i:
            assert err==pytest.approx(.1)
    assert abs(err)<.001

def test_csv():
    b=np.exp(synthetic(2,315)).to_csv(index_label='date').encode()
    assert parse(b).shape==(315,6)
    for x in [b.replace(b'A,B',b'A,A'),b.replace(b'2022-01-03',b'2022-01-04'),b.replace(b'03,',b'03,nan,',1),b[:50]]:
        with pytest.raises(ValueError):
            parse(x)
