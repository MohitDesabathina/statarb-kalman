"""Close-to-close walk-forward simulation on aligned log prices."""
import csv, io, re
from itertools import combinations
import numpy as np
import pandas as pd
from statsmodels.tsa.stattools import coint
from statsmodels.stats.multitest import multipletests

def synthetic(seed, n=756):
    g=np.random.default_rng(seed)
    logs=4+g.normal(0,.015,(n,6)).cumsum(0)
    for i in (0,2):
        e=g.normal(0,.008,n)
        for t in range(1,n):
            e[t]+=.83*e[t-1]
        logs[:,i]=.4+.9*logs[:,i+1]+e
    return pd.DataFrame(logs,index=pd.bdate_range('2022-01-03',periods=n),columns=list('ABCDEF'))

