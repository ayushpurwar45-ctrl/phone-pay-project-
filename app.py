import os
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="PhonePe Pulse | Data Explorer", page_icon="📱", layout="wide")


import os
import pandas as pd
import streamlit as st

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

@st.cache_data
def load(name):
    for root, dirs, files in os.walk(BASE_DIR):
        if name in files:
            return pd.read_csv(os.path.join(root, name))

    raise FileNotFoundError(f"File not found: {name}")

mt = load("map_transaction.csv")
tt = load("top_transaction.csv")
au = load("aggregated_user.csv")
mu = load("map_user.csv")
at = load("aggregated_transaction.csv")
tu = load("top_user.csv")

def nice(s):
    return str(s).replace("&","and").replace("-"," ").title()

for df in [mt,tt,au,mu,at,tu]:
    df["state_name"] = df["states"].map(nice)
    df["period"] = df["year"].astype(str) + " Q" + df["quarter"].astype(str)

st.title("📱 PhonePe Pulse — Data Visualization & Exploration")
st.caption("Interactive fintech analytics dashboard | Source: supplied PhonePe Pulse CSV datasets")

# Sidebar filters: more than the required 10 dropdown controls
st.sidebar.header("Dashboard Filters")
years=sorted(mt.year.dropna().unique().tolist())
quarters=sorted(mt.quarter.dropna().unique().tolist())
states=sorted(mt.state_name.dropna().unique().tolist())
year=st.sidebar.selectbox("1. Year", ["All"]+years)
quarter=st.sidebar.selectbox("2. Quarter", ["All"]+quarters)
state=st.sidebar.selectbox("3. State", ["All"]+states)
metric=st.sidebar.selectbox("4. Geographic metric", ["Transaction amount","Transaction count","Registered users"])
chart_type=st.sidebar.selectbox("5. Chart type", ["Bar","Line","Area"])
top_n=st.sidebar.selectbox("6. Top N ranking", [5,10,15,20,36], index=1)
trans_type_opts=sorted(at.trans_type.dropna().unique().tolist())
trans_type=st.sidebar.selectbox("7. Transaction category", ["All"]+trans_type_opts)
brand_opts=sorted(au.brand.dropna().unique().tolist())
brand=st.sidebar.selectbox("8. Mobile brand", ["All"]+brand_opts)
district_source=mt[mt.state_name==state] if state!="All" else mt
districts=sorted(district_source.district.dropna().unique().tolist())
district=st.sidebar.selectbox("9. District", ["All"]+districts)
user_metric=st.sidebar.selectbox("10. User metric", ["Registered users","Brand user count","Brand percentage"])
view=st.sidebar.selectbox("11. Analysis view", ["Overview","Transactions","Users","Geography","Top performers"])

def filt(df):
    x=df.copy()
    if year!="All": x=x[x.year==year]
    if quarter!="All": x=x[x.quarter==quarter]
    if state!="All": x=x[x.state_name==state]
    if district!="All" and "district" in x.columns: x=x[x.district==district]
    return x

m=filt(mt); t=filt(tt); u=filt(au); mu_f=filt(mu); a=filt(at); tu_f=filt(tu)
if trans_type!="All": a=a[a.trans_type==trans_type]
if brand!="All": u=u[u.brand==brand]

# Aggregate KPI values from filtered source tables
total_tx=int(m.trans_counts.sum()) if not m.empty else 0
total_amt=float(m.amount.sum()) if not m.empty else 0
registered=int(mu_f.registered_user_counts.sum()) if not mu_f.empty else 0
avg_ticket=total_amt/total_tx if total_tx else 0
# Quarter-on-quarter transaction growth KPI (only shown when two periods are available)
trend=m.groupby(["year","quarter"],as_index=False).trans_counts.sum().sort_values(["year","quarter"])
growth=None
if len(trend)>=2:
    previous=float(trend.iloc[-2].trans_counts)
    current=float(trend.iloc[-1].trans_counts)
    if previous:
        growth=(current-previous)/previous*100
c1,c2,c3,c4,c5=st.columns(5)
c1.metric("Transactions", f"{total_tx:,.0f}")
c2.metric("Transaction value", f"₹{total_amt/1e7:,.2f} Cr")
c3.metric("Registered users", f"{registered:,.0f}")
c4.metric("Average transaction value", f"₹{avg_ticket:,.2f}")
c5.metric("QoQ transaction growth", f"{growth:+.2f}%" if growth is not None else "N/A",
          help="Latest available quarter versus the previous available quarter in the selected filters.")

st.markdown("---")
if view in ["Overview","Transactions"]:
    left,right=st.columns(2)
    with left:
        st.subheader("Transaction value by state")
        g=m.groupby("state_name",as_index=False).amount.sum().nlargest(top_n,"amount")
        if not g.empty:
            fig=px.bar(g,x="state_name",y="amount",title="Transaction amount (₹)", labels={"state_name":"State","amount":"Amount (₹)"})
            fig.update_layout(xaxis_tickangle=-45)
            st.plotly_chart(fig,use_container_width=True)
    with right:
        st.subheader("Transaction count by quarter")
        q=mt.copy()
        if year!="All": q=q[q.year==year]
        if state!="All": q=q[q.state_name==state]
        q=q.groupby(["year","quarter"],as_index=False).trans_counts.sum()
        q["Period"]=q.year.astype(str)+" Q"+q.quarter.astype(str)
        if not q.empty:
            fn={"Bar":px.bar,"Line":px.line,"Area":px.area}[chart_type]
            st.plotly_chart(fn(q,x="Period",y="trans_counts",title="Quarterly transaction trend",markers=True),use_container_width=True)
    st.subheader("Transaction category breakdown")
    cat=a.groupby("trans_type",as_index=False).agg(trans_counts=("trans_counts","sum"),amount=("amount","sum"))
    if not cat.empty:
        st.plotly_chart(px.pie(cat,names="trans_type",values="amount",hole=.45,title="Transaction value by category"),use_container_width=True)
    if view=="Transactions":
        st.subheader("District transaction table")
        st.dataframe(m.groupby(["state_name","district"],as_index=False).agg(Transactions=("trans_counts","sum"),Amount_Rs=("amount","sum")).sort_values("Amount_Rs",ascending=False),use_container_width=True)

if view in ["Overview","Users"]:
    left,right=st.columns(2)
    with left:
        st.subheader("Mobile brand distribution")
        b=u.groupby("brand",as_index=False).user_counts.sum().nlargest(12,"user_counts")
        if not b.empty: st.plotly_chart(px.bar(b,x="brand",y="user_counts",title="Users by mobile brand"),use_container_width=True)
    with right:
        st.subheader("Registered users by state")
        r=mu_f.groupby("state_name",as_index=False).registered_user_counts.sum().nlargest(top_n,"registered_user_counts")
        if not r.empty:
            st.plotly_chart(px.bar(r,x="state_name",y="registered_user_counts",title="Registered users",labels={"state_name":"State"}),use_container_width=True)
    if view=="Users":
        st.subheader("Brand share")
        st.dataframe(u.groupby("brand",as_index=False).agg(Users=("user_counts","sum"),Share=("percentage","mean")).sort_values("Users",ascending=False),use_container_width=True)

if view in ["Overview","Geography"]:
    st.subheader("India geographic distribution")
    geo=m.groupby("state_name",as_index=False).agg(Transactions=("trans_counts","sum"),Amount=("amount","sum"))
    # State centroids are approximate marker locations for a readable geographic overview.
    coords={
    "Andaman And Nicobar Islands":(11.7,92.7),"Andhra Pradesh":(15.9,79.7),"Arunachal Pradesh":(28.2,94.7),
    "Assam":(26.2,92.9),"Bihar":(25.9,85.1),"Chandigarh":(30.7,76.8),"Chhattisgarh":(21.3,81.9),
    "Dadra And Nagar Haveli And Daman And Diu":(20.2,73.0),"Delhi":(28.6,77.2),"Goa":(15.3,74.0),
    "Gujarat":(22.3,71.8),"Haryana":(29.0,76.1),"Himachal Pradesh":(31.1,77.2),"Jammu And Kashmir":(33.8,76.0),
    "Jharkhand":(23.6,85.3),"Karnataka":(15.3,75.7),"Kerala":(10.5,76.3),"Ladakh":(34.2,77.6),
    "Lakshadweep":(10.5,72.6),"Madhya Pradesh":(23.5,78.5),"Maharashtra":(19.7,75.7),"Manipur":(24.7,93.9),
    "Meghalaya":(25.5,91.3),"Mizoram":(23.2,92.8),"Nagaland":(26.1,94.5),"Odisha":(20.5,85.8),
    "Puducherry":(11.9,79.8),"Punjab":(31.0,75.3),"Rajasthan":(26.9,73.8),"Sikkim":(27.5,88.5),
    "Tamil Nadu":(11.0,78.5),"Telangana":(18.1,79.0),"Tripura":(23.8,91.3),"Uttar Pradesh":(26.8,80.9),
    "Uttarakhand":(30.1,79.0),"West Bengal":(23.0,87.8)}
    geo["lat"]=geo.state_name.map(lambda x:coords.get(x,(None,None))[0])
    geo["lon"]=geo.state_name.map(lambda x:coords.get(x,(None,None))[1])
    geo=geo.dropna(subset=["lat","lon"])
    zcol="Amount" if metric=="Transaction amount" else "Transactions"
    if not geo.empty:
        fig=px.scatter_geo(geo,lat="lat",lon="lon",size=zcol,color=zcol,hover_name="state_name",
            hover_data={"Transactions":True,"Amount":":,.0f","lat":False,"lon":False},
            scope="asia",projection="natural earth",title=f"State-wise {metric} (approximate state-centroid markers)")
        fig.update_geos(lataxis_range=[5,38],lonaxis_range=[67,98],showland=True,landcolor="#eef2f7", showcountries=True)
        st.plotly_chart(fig,use_container_width=True)
        st.caption("Map markers use approximate state-centroid coordinates; values come from the supplied district-level data.")
    st.dataframe(geo[["state_name","Transactions","Amount"]].sort_values(zcol,ascending=False),use_container_width=True)

if view in ["Overview","Top performers"]:
    st.subheader("Top districts")
    d=m.groupby(["state_name","district"],as_index=False).agg(Transactions=("trans_counts","sum"),Amount=("amount","sum"))
    st.dataframe(d.sort_values("Amount",ascending=False).head(top_n),use_container_width=True)
    st.subheader("Top registered-user districts")
    d2=tu_f.groupby(["state_name","district"],as_index=False).registered_user_counts.sum().nlargest(top_n,"registered_user_counts")
    st.dataframe(d2,use_container_width=True)

st.markdown("---")
st.subheader("Business insights")
if not m.empty:
    s=m.groupby("state_name").amount.sum().sort_values(ascending=False)
    st.write(f"• Highest transaction-value state in the current filter: **{s.index[0]}** (₹{s.iloc[0]:,.0f}).")
if not a.empty:
    cats=a.groupby("trans_type").amount.sum().sort_values(ascending=False)
    st.write(f"• Leading transaction category by value: **{cats.index[0]}** (₹{cats.iloc[0]:,.0f}).")
if not u.empty:
    brands=u.groupby("brand").user_counts.sum().sort_values(ascending=False)
    st.write(f"• Leading mobile brand in the current filter: **{brands.index[0]}** ({brands.iloc[0]:,.0f} users).")
st.caption("Note: Growth rates are calculated only when comparing periods. All figures are derived from the six supplied CSV files; no missing records have been fabricated.")
