from pathlib import Path
import pandas as pd, plotly.express as px, streamlit as st

ROOT = Path(__file__).resolve().parents[1]
st.set_page_config(page_title="Zippto Night Owl", page_icon="🌙", layout="wide")
COL = {"Night": "#F5B942", "Day": "#6C8CFF", "control": "#6C8CFF", "free_delivery": "#F5B942"}

@st.cache_data
def load():
    R = ROOT / "data/raw"
    o = pd.read_csv(ROOT / "data/processed/orders_clean.csv")
    o = o[o.status == "DELIVERED"].copy()
    e = pd.read_csv(R / "experiment_assignment.csv")[["customer_id", "experiment_group"]]
    rc = pd.read_csv(R / "cost_rider_by_hour.csv"); rc.columns = ["hour", "cost"]
    o = o.merge(e, on="customer_id", validate="m:1")
    # store cost per order is fixed before filtering: INR 2,300 / orders in that store-night
    night = o.is_night & o.since_launch
    n = night.groupby([o.store_id, o.created_at_ist.str[:10]]).transform("sum")
    o["cm"] = (0.22 * (o.gmv - o.discount) + o.delivery_fee - o.hour.map(rc.set_index("hour").cost) - 7
               - (2300 / n.where(night)).fillna(0))
    o["period"] = o.is_night.map({True: "Night", False: "Day"})
    o["band"] = o.hour.map(lambda h: f"Night 0{h}" if h < 4 else "Morning" if h < 12 else "Afternoon" if h < 17 else "Evening")
    return o, e

o, e = load()
st.title("🌙 Zippto Night Owl")
s = st.sidebar
cities = s.multiselect("City", sorted(o.city.unique()), default=sorted(o.city.unique()))
order = ["Night 00", "Night 01", "Night 02", "Night 03", "Morning", "Afternoon", "Evening"]
bands = s.multiselect("Hour band", order, default=order)
weeks = s.slider("Week (launch is week 9)", 1, 16, (9, 16))
groups = s.multiselect("Experiment group", ["control", "free_delivery"], default=["control", "free_delivery"])
f = o[o.city.isin(cities) & o.hour.notna() & o.band.isin(bands) & o.week.between(*weeks) & o.experiment_group.isin(groups)]
if f.empty:
    st.warning("No orders match these filters."); st.stop()

post = f[f.since_launch]
rep = post[post.is_night].customer_id.value_counts()
k = st.columns(6)
k[0].metric("Orders", f"{len(f):,}")
k[1].metric("GMV", f"₹{f.gmv.sum()/1e7:.2f} cr")
k[2].metric("AOV", f"₹{f.gmv.mean():.2f}")
k[3].metric("CM / order", f"₹{post.cm.mean():.2f}" if len(post) else "n/a")
k[4].metric("Night repeat rate", f"{(rep >= 2).mean():.2%}" if len(rep) else "n/a")
k[5].metric("On-time", f"{f.on_time.astype(float).mean():.2%}")
st.caption("GMV is before refunds. CM and repeat rate use orders since launch only. Night is promised in 15 minutes, day in 10. "
           "Filtered CM keeps each order's share of its store-night cost.")

def show(where, fig):
    fig.update_layout(height=340, margin=dict(l=10, r=10, t=50, b=10), paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
    where.plotly_chart(fig)

overview, economics, experiment, drill = st.tabs(["Demand", "Economics", "Experiment", "Drill-down"])
with overview:
    a, b = st.columns(2)
    show(a, px.pie(f, names="period", hole=.55, color="period", color_discrete_map=COL, title="Night vs day orders"))
    g = f.groupby("city", as_index=False).gmv.sum().sort_values("gmv", ascending=False)
    show(b, px.bar(g, x="city", y="gmv", title="GMV by city (INR)"))
    h = f.groupby(["hour", "period"], as_index=False).size()
    show(a, px.bar(h, x="hour", y="size", color="period", color_discrete_map=COL, title="Orders by hour (IST)"))
    w = f.groupby(["week", "period"], as_index=False).size()
    show(b, px.line(w, x="week", y="size", color="period", color_discrete_map=COL, markers=True, title="Orders by week"))
with economics:
    a, b = st.columns(2)
    if len(post):
        c = post.groupby(["city", "period"], as_index=False).cm.mean()
        show(a, px.bar(c, x="city", y="cm", color="period", barmode="group", color_discrete_map=COL, title="CM per order by city (INR)"))
    r = f.groupby("band")[["refund_amount", "gmv"]].sum().reindex(order).dropna()
    r["rate"] = 100 * r.refund_amount / r.gmv
    show(b, px.bar(r.reset_index(), x="band", y="rate", title="Refund rate by hour band (%)"))
with experiment:
    if len(post):
        users = e.groupby("experiment_group").size()   # all assigned users, including non-orderers
        x = post[post.is_night].groupby(["week", "experiment_group"]).size().reset_index(name="n")
        x["per_user"] = x.n / x.experiment_group.map(users)
        if len(x):
            show(st, px.line(x, x="week", y="per_user", color="experiment_group", color_discrete_map=COL, markers=True, title="Night orders per assigned user"))
        t = post.groupby("experiment_group").agg(orders=("cm", "size"), aov=("gmv", "mean"), cm_per_order=("cm", "mean"))
        t.insert(0, "assigned_users", users.reindex(t.index))
        t["orders_per_user"] = t.orders / t.assigned_users
        st.dataframe(t.round(3))
        st.caption("City filtering uses order city, so per-user values with a city filter are shares of the whole group. "
                   "Significance tests are in notebook 04 (unfiltered).")
    else:
        st.info("Select weeks 9 to 16 to see the experiment.")
with drill:
    city = st.selectbox("City", sorted(f.city.unique()))
    d = f[f.city == city].groupby(["store_id", "period"]).agg(orders=("gmv", "size"), gmv=("gmv", "sum"), aov=("gmv", "mean"), cm_per_order=("cm", "mean"))
    st.dataframe(d.round(2))
    if not f.since_launch.all():
        st.caption("CM in this table includes pre-launch orders.")
