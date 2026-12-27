import json
# Run Streamlit from the repository root.
from pathlib import Path
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="Night Owl · Zippto", page_icon="🌙", layout="wide", initial_sidebar_state="collapsed")
NIGHT, DAY = "#5b54d6", "#b87400"
CONTROL, FREE = "#8a94a6", "#1d5fc4"
GAIN, LOSS = "#14804a", "#c2412d"
TEXT, MUTED, GRID = "#1b2240", "#5a6480", "#dfe3ec"
st.markdown("""<style>
[data-testid="stAppViewContainer"],.stApp{background:#f6f7fb;color:#1b2240}
header[data-testid="stHeader"]{background:transparent;height:0}
[data-testid="stToolbar"],#MainMenu,footer{display:none}
.block-container{max-width:1520px;padding:1.35rem 3.5% 3rem}
[data-testid="stVerticalBlock"]{gap:.75rem}
[data-testid="stHorizontalBlock"]{gap:.85rem}
.brand{display:flex;align-items:center;gap:14px;font-size:28px;font-weight:750;letter-spacing:-1px}
.brand small{font-size:11px;color:#5b54d6;letter-spacing:2px;display:block;font-weight:750}
.dates{margin-left:auto;font-size:13px;color:#5a6480;letter-spacing:0;font-weight:500;text-align:right}
[data-testid="stRadio"] [role="radiogroup"]{gap:1.7rem;border-bottom:1px solid #dfe3ec}
[data-testid="stRadio"] label{padding:5px 0 11px;margin:0!important;border-bottom:3px solid transparent}
[data-testid="stRadio"] label>div:first-child{display:none}
[data-testid="stRadio"] label:has(input:checked){border-color:#5b54d6}
[data-testid="stRadio"] label p{color:#5a6480;font-weight:600}
[data-testid="stRadio"] label:has(input:checked) p{color:#5b54d6}
[data-testid="stSelectbox"] label p{color:#5a6480;font-size:13px}
[data-baseweb="select"]>div{background:#ffffff;border:1px solid #dfe3ec;border-radius:9px;color:#1b2240}
.kpis{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:12px;margin:6px 0}
.kpi{background:white;border:1px solid #dfe3ec;border-radius:14px;padding:16px}
.kpi span,.kpi small{font-size:13px;color:#5a6480}.kpi small{display:block;font-size:11px;color:#5a6480}
.kpi b{display:block;font-size:clamp(20px,2vw,31px);letter-spacing:-.8px;margin:6px 0;font-weight:700}
[data-testid="stVerticalBlockBorderWrapper"],[data-testid="stLayoutWrapper"]:has(>div>div[data-testid="stVerticalBlock"]){border-color:#dfe3ec!important}
.title{font-size:17px;font-weight:650;color:#1b2240}.sub{font-size:13px;color:#5a6480;margin-top:3px}
.callout{background:#eeedfc;border-left:3px solid #5b54d6;padding:12px 16px;color:#1b2240;border-radius:6px;font-size:14px}
[data-testid="stVerticalBlockBorderWrapper"],[data-testid="stVerticalBlock"][style*="border:"],.st-key-firstchart,.st-key-secondchart,.st-key-hourchart,.st-key-policy,.st-key-citypolicy{background:white;border-radius:14px}
[data-testid="stSelectbox"] [role="combobox"]{color:#1b2240}
.kpi{box-shadow:0 2px 5px #1b224006}
[data-testid="stLayoutWrapper"]:has(>div>div[data-testid="stVerticalBlock"] .js-plotly-plot){background:white;border-radius:14px}
[data-testid="stButton"] button{padding-inline:5px}
@media(min-width:641px) and (max-width:900px){
[data-testid="stHorizontalBlock"]:has(.js-plotly-plot){flex-direction:column}
[data-testid="stHorizontalBlock"]:has(.js-plotly-plot)>[data-testid="stColumn"]{width:100%!important;flex:auto!important}
}
@media(max-width:1100px){.kpis{grid-template-columns:repeat(3,1fr)}}
@media(max-width:650px){.kpis{grid-template-columns:repeat(2,1fr)}.brand{font-size:22px}.dates{font-size:11px}.block-container{padding-top:2rem}}
</style>""",unsafe_allow_html=True)

@st.cache_data
def load():
    path = Path(__file__).parent / "aggregates"
    return [pd.read_parquet(path / f"{name}.parquet") for name in ("summary","hourly","sizes")]

data, hourly, sizes = load()
analysis = json.loads((Path(__file__).parent / "aggregates/experiment.json").read_text())
effects = analysis["effects"]
scenarios = analysis["scenarios"]
markets = sorted(set(data.market) - {"All"})
weeks = [f"W{i}" for i in range(1,9)]
arms = {"All":"Both groups","control":"Control","free_delivery":"Free delivery"}
bands = {"All":"All hours","Night":"Night · 00–04","Day":"Day · 04–24","04-06":"04–06","06-22":"06–22","22-24":"22–24"}
labels = {"market": ["All"]+markets, "segment":list(bands), "window_name":["All"]+weeks, "cohort":list(arms)}
week_labels = {"All":"All 8 weeks"}
for i,w in enumerate(weeks):
    start = pd.Timestamp("2026-09-28")+pd.Timedelta(weeks=i)
    week_labels[w] = f"{w} · {start:%d %b} – {start+pd.Timedelta(days=6):%d %b}"

st.markdown("""<div class="brand"><svg width="52" height="52" viewBox="0 0 52 52">
<rect width="52" height="52" fill="#5b54d6" rx="15"/><path fill="#f1efff" d="M9 13L23 19Q26 18 29 19L43 13V29Q42 40 26 43Q10 40 9 29Z"/>
<g fill="#302653"><circle cx="19" cy="27" r="7"/><circle cx="33" cy="27" r="7"/></g>
<path fill="#5b54d6" d="M23 34H29L26 38Z"/><g fill="white"><circle cx="21" cy="25" r="2"/><circle cx="35" cy="25" r="2"/></g>
<path fill="#ffda7a" d="M27 5L28 10L33 11L28 12L27 17L26 12L21 11L26 10Z"/></svg>
<div><small>ZIPPTO &nbsp; / &nbsp; DELIVERY ANALYTICS</small>Night Owl</div>
<div class="dates">28 Sep – 22 Nov 2026<br>8 weeks since launch · IST</div></div>""",unsafe_allow_html=True)
page = st.radio("Report page",["Overview","Profitability","Customers & operations","Experiment"],horizontal=True,label_visibility="collapsed")

def reset():
    for key in labels:
        st.session_state[key]="All"
    st.session_state["focus"]="All"

cols=st.columns([1,1,1.15,1,.69],vertical_alignment="bottom")
for col,key,title,fmt in zip(cols,labels,["City","Hour band · IST","Week","Experiment group"],
        [lambda x: "All cities" if x=="All" else x, bands.get,week_labels.get,arms.get]):
    col.selectbox(title,labels[key],format_func=fmt,key=key)
cols[4].button("Reset",on_click=reset,width="stretch")
filters={k:st.session_state[k] for k in labels}
city,band,week,arm=filters.values()

def select(vary=None, **replace):
    settings={**filters,"location":"All",**replace}
    mask=pd.Series(True,index=data.index)
    for key,value in settings.items():
        if key!=vary:
            mask &= data[key].eq(value)
    if vary:
        mask &= data[vary].ne("All")
    return data[mask].copy()

def title(text,sub=""):
    st.markdown(f'<div class="title">{text}</div><div class="sub">{sub}</div>',unsafe_allow_html=True)

def note(text):
    st.markdown(f'<div class="callout">{text}</div>',unsafe_allow_html=True)

def chart(fig,height=260,legend=False):
    fig.update_layout(height=height, margin=dict(l=4,r=12,b=5,t=6),showlegend=legend,
        paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color=MUTED,size=12),hoverlabel=dict(bgcolor="white",font_color=TEXT),
        legend=dict(orientation="h",y=1.05,x=0,yanchor="bottom"),hovermode="closest",separators=".,")
    fig.update_xaxes(showgrid=False,automargin=True,zeroline=False)
    fig.update_yaxes(gridcolor=GRID,zerolinecolor="#8a94a6",automargin=True)
    st.plotly_chart(fig,theme=None,width="stretch",config={"displayModeBar":False})

def lines(frame,series,suffix="",height=260):
    fig=go.Figure()
    for name,values,color in series:
        fig.add_scatter(x=frame,y=values,name=name,mode="lines+markers",
            marker=dict(size=7, symbol="square" if color in [CONTROL, DAY] else "circle"),line=dict(color=color,width=3,dash="dash" if color==CONTROL else "solid"),
            hovertemplate="%{x} · "+name+"<br>%{y:,.2f}"+suffix+"<extra></extra>")
    fig.update_yaxes(rangemode="tozero")
    chart(fig,height,len(series)>1)

def bars(x,y,colors=NIGHT,prefix="",suffix="",height=260):
    fig=go.Figure(go.Bar(x=x,y=y,marker_color=colors,marker_cornerradius=5,
        text=[f"{prefix}{v:,.2f}{suffix}" for v in y],textposition="outside",cliponaxis=False,
        textfont_color=TEXT,hovertemplate="%{x}<br>"+prefix+"%{y:,.2f}"+suffix+"<extra></extra>"))
    pad=max(abs(v) for v in y)*.23 or 1
    fig.update_yaxes(range=[min(0,min(y))-pad,max(0,max(y))+pad],tickprefix=prefix,ticksuffix=suffix)
    chart(fig,height)

def detail(frame,key):
    x=frame.sort_values(key)
    view=pd.DataFrame({"Detail":x[key],"Orders":x.orders.astype(int),"GMV ₹":x.sales,
        "AOV ₹":x.sales/x.orders,"Margin ₹/order":x.contribution/x.orders,
        "Repeat %":100*x.repeats/x.buyers,"On time %":100*x.timely/x.orders,
        "Refund %":100*x.refunded/x.sales})
    st.dataframe(view.round(2),hide_index=True,width="stretch")

def cards(items):
    html='<div class="kpis">'
    for label,value,sub,color in items:
        html+=f'<div class="kpi"><span>{label}</span><b style="color:{color}">{value}</b><small>{sub}</small></div>'
    st.markdown(html+'</div>',unsafe_allow_html=True)

s=select()
if s.empty:
    st.info("No delivered orders match these filters. No deliveries were recorded from 04:00 to 06:00 IST. Choose another hour band or reset.")
    st.stop()
r=s.iloc[0]
n=r.orders
margin=r.contribution/n
gmv=f"₹{r.sales/1e7:.2f} Cr" if r.sales>=1e7 else f"₹{r.sales/1e5:.2f} L" if r.sales>=1e5 else f"₹{r.sales:,.0f}"
cards([("Orders",f"{n:,.0f}","Delivered",TEXT),("GMV",gmv,"Before refunds",TEXT),
       ("Avg. order value",f"₹{r.sales/n:,.2f}","GMV per delivery",TEXT),
       ("Margin / order",f"₹{margin:,.2f}","After allocated costs",GAIN if margin>=0 else LOSS),
       ("Repeat rate",f"{100*r.repeats/r.buyers:.2f}%",f"{r.repeats:,.0f} repeat buyers",TEXT),
       ("On time",f"{100*r.timely/n:.2f}%","Within promise",TEXT)])
weekly=select("window_name").sort_values("window_name") if week=="All" else s
by_city=select("market") if city=="All" else select("location")
axis="market" if city=="All" else "location"
by_city["margin"]=by_city.contribution/by_city.orders
by_city=by_city.sort_values("margin",ascending=False)
def cities():
    title("Contribution by city" if city=="All" else f"Contribution by store · {city}","INR per delivered order · includes the night-store bill")
    bars(by_city[axis],by_city.margin,[LOSS if v<0 else GAIN for v in by_city.margin],"₹")

def hours():
    h=hourly
    for key,v in [("city",city),("wk",week),("arm",arm)]:
        if v!="All": h=h[h[key]==v]
    limits={"All":(0,24),"Night":(0,4),"Day":(4,24),"06-22":(6,22),"22-24":(22,24)}
    clock=range(*limits[band])
    counts=h.groupby("hour_ist").orders.sum().reindex(clock,fill_value=0)
    assert counts.sum()==n
    title("When orders arrive","Orders by placement hour · indigo marks midnight to 4 AM")
    fig=go.Figure(go.Bar(x=list(clock),y=counts,marker_color=[NIGHT if i<4 else DAY for i in clock],
        hovertemplate="%{x:02d}:00 IST · %{y:,} orders<extra></extra>"))
    fig.update_xaxes(dtick=2 if len(clock)>16 else 1)
    chart(fig)

def split():
    if band=="All":
        return [("Day","Day",DAY),("Night","Night",NIGHT)]
    return [(band,bands[band],NIGHT if band=="Night" else DAY)]

if page=="Overview":
    a,b=st.columns([1.3,1])
    with a.container(border=True, key="firstchart"):
        if week=="All":
            title("Weekly demand","Delivered orders · W1 starts 28 September")
            series=[]
            for key,name,color in split():
                frame=select("window_name",segment=key).sort_values("window_name")
                series.append((name,frame.orders,color))
            lines(weeks,series)
        else: hours()
    with b.container(border=True, key="secondchart"): cities()
    note(f"Across this selection, ₹{(r.revenue-r.rider-r.packaging)/n:,.2f} remains per order before store costs. The allocated store bill averages ₹{r.fixed/n:,.2f}, leaving <b>₹{margin:,.2f}</b> per order.")
    if week=="All":
        with st.container(border=True, key="hourchart"):hours()
elif page=="Profitability":
    a,b=st.columns([1.2,1])
    with a.container(border=True, key="firstchart"):
        title("Where the money goes","Average INR per order · start with 22% of discounted goods")
        amounts=[(r.revenue-r.fees)/n,r.fees/n,-r.rider/n,-r.packaging/n,-r.fixed/n]
        fig=go.Figure(go.Waterfall(x=["Goods","Fees","Rider","Packing","Store","Margin"],
            y=amounts+[0],measure=["relative"]*5+["total"],text=[f"{x:.2f}" for x in amounts+[margin]],
            textposition="outside",connector_line_color=MUTED,increasing_marker_color=GAIN,
            decreasing_marker_color=LOSS,totals_marker_color=GAIN if margin>=0 else LOSS))
        fig.update_yaxes(range=[min(margin,0)-28,sum(amounts[:2])+32])
        chart(fig,290)
    with b.container(border=True, key="secondchart"):cities()
    note(f"Net revenue ₹{r.revenue:,.2f} · Rider ₹{r.rider:,.2f} · Packaging ₹{r.packaging:,.2f} · Store ₹{r.fixed:,.2f} · <b>Contribution ₹{r.contribution:,.2f}</b>")
    st.divider()
    scope = "All cities" if city == "All" else city
    title("Would charging everyone cover night costs?", f"{scope} · Night only · All 8 weeks · Only the city filter applies to this section")
    case = scenarios[city]
    policy_keys = ["control", "observed", "free_delivery"]
    values = [case[k] for k in policy_keys]
    a,b = st.columns(2)
    with a.container(border=True, key="policy"):
        title("Night contribution · " + scope, "Eight-week total in INR · Mixed fees show actual results")
        bars(["All pay ₹25", "Mixed fees", "All free"], values,
             [GAIN if v >= 0 else LOSS for v in values], "₹", height=280)
    with b.container(border=True, key="citypolicy"):
        title("If everyone pays ₹25", "City estimates and 95% intervals · dashed line marks break-even")
        names = markets if city == "All" else [city]
        names = sorted(names, key=lambda name: scenarios[name]["control"])
        estimates = [scenarios[name]["control"] for name in names]
        errors = [scenarios[name]["control_error"] for name in names]
        fig = go.Figure(go.Scatter(x=estimates, y=names, mode="markers",
            marker=dict(size=12, color=[GAIN if v>=0 else LOSS for v in estimates]),
            error_x=dict(type="data", array=errors, color=MUTED, thickness=2),
            customdata=[[v-e,v+e] for v,e in zip(estimates,errors)],
            hovertemplate="%{y}<br>₹%{x:,.0f}<br>95% interval: ₹%{customdata[0]:,.0f} to ₹%{customdata[1]:,.0f}<extra></extra>"))
        fig.add_vline(x=0, line_dash="dash", line_color=MUTED)
        fig.update_xaxes(rangemode="tozero",tickprefix="₹",tickformat="~s",nticks=5)
        chart(fig,280)
    direction = "loss" if values[0] < 0 else "surplus"
    note(f"At regular fees, the estimated eight-week {direction} is <b>₹{abs(values[0]):,.0f}</b> for {scope}. Estimated improvement over mixed fees: <b>₹{values[0]-values[1]:,.0f}</b>. "
         "The model applies each group’s average to all assigned customers and subtracts the scheduled store bill once.")
    with st.expander("Scenario assumptions and uncertainty"):
        st.write("Both projections assume unchanged capacity, costs and customer behaviour within each pricing policy. Intervals capture sampling uncertainty only. City estimates use local group averages and may sum to a slightly different number than the pooled estimate.")
        for key,label in [("control","All pay ₹25"),("free_delivery","All free")]:
            value, error = case[key], case[key+"_error"]
            st.write(f"{label} · 95% interval from ₹{value-error:,.0f} to ₹{value+error:,.0f}")
    st.divider()
    title("Economics by week","Current filters · All monetary columns in INR")
    st.dataframe(weekly[["window_name","sales","discounts","fees","revenue","rider","packaging","fixed","contribution"]].rename(columns={"window_name":"Week"}).round(2),hide_index=True,width="stretch")
elif page=="Customers & operations":
    note(f"<b>{r.buyers:,.0f} buyers</b> · {r.buyers-r.repeats:,.0f} ordered once · Average delivery {r.minutes/n:.1f} min · Refunded GMV {100*r.refunded/r.sales:.2f}% · Net GMV ₹{r.sales-r.refunded:,.2f}")
    a,b=st.columns(2)
    with a.container(border=True, key="firstchart"):
        title("How often did buyers return?","Within the selected period and filters")
        fig=go.Figure(go.Pie(labels=["One order","Two or more"],values=[r.buyers-r.repeats,r.repeats],
            hole=.64,marker_colors=["#bfc9e0",NIGHT],textinfo="percent",textposition="outside",textfont_color=TEXT,sort=False))
        chart(fig,280,True)
    with b.container(border=True, key="secondchart"):
        title("Delivery reliability","Share delivered within each order’s promised minutes")
        bars(by_city[axis],100*by_city.timely/by_city.orders,NIGHT,suffix="%",height=280)
    title("Weekly service and repeat purchase","Weekly repeat counts buyers with 2+ orders within that week.")
    detail(weekly,"window_name")
else:
    title("Selected orders by assignment","The six cards and this table use the current filters. The randomized comparison below uses the full experiment.")
    detail(select("cohort") if arm=="All" else s,"cohort")
    st.divider()
    title("Free delivery experiment · fixed comparison","All cities · Night · Weeks 1–8 · All 42,000 assigned customers, including non-buyers")
    orders = effects["Orders per user"]
    money = effects["Contribution per user"]
    lift = 100 * orders["gap"] / orders["control"]
    note(f"Free delivery increased night orders per assigned user by <b>{lift:.2f}%</b>. Contribution fell by <b>₹{abs(money['gap']):.2f} per user</b> before shared store costs. The order gap narrowed over time.")
    a,b=st.columns([1.25,1])
    with a.container(border=True, key="firstchart"):
        title("Orders per 100 assigned users","A constant denominator across all eight weeks")
        series=[]
        for key,color in [("control",CONTROL),("free_delivery",FREE)]:
            frame=select("window_name",market="All",segment="Night",cohort=key).sort_values("window_name")
            count=sizes.set_index("arm").loc[key,"users"]
            series.append((arms[key],100*frame.orders/count,color))
        lines(weeks,series)
    with b.container(border=True, key="secondchart"):
        title("Contribution per assigned user","Before store bills · full eight weeks")
        bars(["Control","Free delivery"],[money["control"],money["free_delivery"]],[CONTROL,FREE],"₹")
    title("Treatment effects · free delivery minus control","95% confidence intervals · pp = percentage points. A range spanning zero leaves the direction uncertain.")
    rows = []
    for metric, values in effects.items():
        unit = "₹" if metric in ("Average basket", "Contribution per user") else ""
        pct = "%" if metric == "Conversion" else ""
        pp = " pp" if pct else ""
        digits = 4 if metric == "Orders per user" else 2
        def fmt(key, difference=False):
            value = values[key]
            sign = ("+" if value >= 0 else "−") if difference else ""
            return f"{sign}{unit}{abs(value):.{digits}f}{pp if difference else pct}"
        rows.append([metric, fmt("control"), fmt("free_delivery"), fmt("gap", True),
                     fmt("low", True) + " to " + fmt("high", True),
                     "<0.001" if values["p"] < .001 else f"{values['p']:.3f}"])
    st.table(pd.DataFrame(rows, columns=["Metric","Control","Free delivery","Difference","95% interval","p-value"]).set_index("Metric"))
st.divider()
title("Explore the breakdown","Choose a city to inspect individual stores, then a week to see the figures for that store and week.")
left,right=st.columns(2)
if city!="All":
    focus=city
    left.caption(f"Selected city · {city}")
else:
    focus=left.selectbox("Drill into city",["All"]+markets,key="focus")
if focus=="All":
    detail(by_city,"market")
else:
    rows=select("location",market=focus)
    shop=right.selectbox("Drill into store",["All"]+sorted(rows.location.unique()))
    if shop=="All":detail(rows,"location")
    else:
        breakdown=select("window_name",market=focus,location=shop) if week=="All" else select(market=focus,location=shop)
        detail(breakdown,"window_name")
with st.expander("Definitions and calculation notes"):
    st.write(f"Gross merchandise value (GMV) ₹{r.sales:,.2f}. Average order value = GMV / delivered orders. L = lakh, Cr = crore.")
    st.write("Repeat rate counts buyers with two or more deliveries among buyers matching all selected filters. On time includes deliveries exactly at the promised time. Refunds follow the original purchase.")
    st.write("Contribution = 22% of (GMV − discount) + customer fees − rider − packaging − allocated store expenses. Refunds affect net GMV and the refund rate separately. Each ₹2,300 bill is shared across that store’s night orders before filtering. All 896 store-nights had orders.")
    st.write("Store numbers are anonymous labels within each city. The experiment estimates and intervals are from the M4 customer-level analysis. Filtered group results are descriptive.")
