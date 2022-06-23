import streamlit as st
from controls import controls
from trades import closed_trades
from engine import synthetic,simulate,parse,np,csv

st.set_page_config(page_title="Spread lab",layout="wide")
st.caption("STATARB   /   14     •     WALK-FORWARD RESEARCH")
st.title("Spread lab")
st.write("Which pairs survive selection, hedge drift and trading costs?")
opts,file=controls(dict(seed=("Seed",0,99999,12,1),fdr=("Discovery rate (%)",1,20,5,1),
    entry=("Entry (tenths of σ)",5,35,16,1),stop=("Maximum holding days",1,40,15,1),
    fee=("Cost per leg (bp)",0,100,5,1)),"Aligned prices · date,A,B,… · 315–1260 rows")
seed=opts.pop('seed')
try:
    panel=synthetic(seed) if file is None else parse(file.getvalue())
    key=(seed,tuple(opts.items()),None if file is None else file.getvalue())
    if st.session_state.get("walk_key")!=key:
        d,s=simulate(panel,planted=file is None,**opts)
        st.session_state.walk_result=(d,s,closed_trades(d))
        st.session_state.walk_key=key
    d,s,trades=st.session_state.walk_result
except (ValueError,csv.Error,np.linalg.LinAlgError,OverflowError):
    st.error("Check ordered ISO dates, unique symbols and positive prices. Extreme moves can exhaust capital.")
    st.stop()
path=100*(1+d[['net','gross']]).cumprod()
chosen=s[s.decision=='selected']
for col,label,value in zip(st.columns(3),['Net return','Gross return','Selected windows'],
    [f"{path.net.iloc[-1]-100:+.2f}%",f"{path.gross.iloc[-1]-100:+.2f}%",f"{len(chosen)} / {len(d)//63}"]):
    col.metric(label,value)
st.subheader("Growth of 100")
st.line_chart(path,color=['#dd824c','#009e95'],height=235)
st.caption("252 training closes · 63 evaluation closes · one pair at a time · incomplete windows omitted")
st.subheader("Closed trades")
if trades.empty:
    st.info("No positions opened under these thresholds.")
else:
    scope=st.selectbox("Exit reason",["All",*sorted(trades.Reason.unique())])
    shown=trades if scope=="All" else trades[trades.Reason==scope]
    a,b,c=st.columns(3)
    a.metric("Positions",len(shown))
    b.metric("Profitable after fees",f"{(shown.Net>0).mean():.1%}")
    c.metric("Median cost drag",f"{shown['Cost drag'].median()*10000:.2f} bp")
    display=shown.copy()
    for column in ["Gross","Net","Cost drag","Worst path"]:
        display[column]=display[column].map("{:.3%}".format)
    st.dataframe(display,hide_index=True)
    st.caption("Sessions count close-to-close periods. Worst path is the lowest cumulative net return from entry. Cost drag includes entry, hedge changes and exit.")
    st.download_button("Export selected trades",shown.to_csv(index=False),"closed-trades.csv","text/csv")
st.subheader("Selection history")
if file is None:
    st.write(f"Decoys selected in {sum(chosen.source=='decoy')} windows. Repeated screens can still find chance relationships.")
st.dataframe(s if st.checkbox("Include rejected pairs") else chosen,hide_index=True)
st.write("Enter on a large innovation, exit within 0.25 σ or on crossing the mean. At each window end both legs close. Past fit offers no guarantee.")
st.download_button("Download daily diagnostics",d.to_csv(),"walk.csv")
