"""Physical fundamentals, pipeline capacity, toll and LNG analysis.

All calculations use the checked-in snapshot; source observations are not altered.
"""
from pathlib import Path
import calendar
import json
import hashlib
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.dates as mdates

BASE = Path(__file__).resolve().parent
DATA, OUT, ROOT = BASE/"data", BASE/"outputs", BASE.parent
M3K_TO_BCF = 35_314.66672148859 / 1e9  # 1,000 m3 -> 35,314.6667 ft3
GJ_PER_MMBTU = 1.055056

def read(name):
    return pd.read_csv(DATA/name)

def write(df, name):
    df.to_csv(OUT/name, index=False, float_format="%.8f")

def verify_inputs():
    manifest = json.loads((DATA/"sources.json").read_text())
    for file, digest in manifest["prepared_inputs"].items():
        assert hashlib.sha256((DATA/file).read_bytes()).hexdigest() == digest, file

def price_panel():
    px = read("monthly_prices.csv")
    px["alberta_reference_usd_mmbtu"] = (
        px.alberta_reference_cad_gj * GJ_PER_MMBTU / px.cad_per_usd
    )
    px["reference_hh_basis"] = px.alberta_reference_usd_mmbtu-px.hh_usd_mmbtu
    px["calendar_days"] = pd.PeriodIndex(px.month,freq="M").days_in_month
    return px

def province_panel():
    stat = read("statcan_provinces.csv.gz")
    w = stat.pivot(index=["month","province"],columns="variable",values="value_thousand_m3")
    # Sum across three provinces with full coverage for that component.
    m = w.groupby(level="month").sum(min_count=3).sort_index()
    for c in m.columns:
        m[c] *= M3K_TO_BCF
    days = pd.PeriodIndex(m.index,freq="M").days_in_month
    m["production_bcfd"] = m.production / days
    m["consumer_deliveries_bcfd"] = m.deliveries / days
    m["res_com_bcfd"] = (m.residential + m.commercial) / days
    m["industrial_bcfd"] = m.industrial / days
    m["exports_bcfd"] = m.exports / days
    m["storage_net_injection_bcf"] = m.closing_storage-m.opening_storage
    m["storage_normal_bcf"] = m.closing_storage.groupby(
        pd.PeriodIndex(m.index,freq="M").month
    ).transform(lambda x: x.shift(1).rolling(5,min_periods=5).mean())
    m["storage_anomaly_bcf"] = m.closing_storage-m.storage_normal_bcf
    return m.reset_index()

def pipeline_panel():
    flow = read("flow_daily.csv.gz").sort_values(["pipeline","point","date"])
    flow["month"] = flow.date.str[:7]
    keys=["pipeline","point"]
    valid = (flow.capacity_thousand_m3d > 0) & flow.flow_thousand_m3d.notna() & (flow.flow_thousand_m3d>=0)
    flow.loc[~valid,["capacity_thousand_m3d","flow_thousand_m3d"]] = np.nan
    flow["utilization"] = flow.flow_thousand_m3d/flow.capacity_thousand_m3d
    flow["previous_30d_median_capacity"] = flow.groupby(keys).capacity_thousand_m3d.transform(
        lambda s:s.shift(1).rolling(30,min_periods=30).median()
    )
    flow["capacity_drop_day"] = np.where(
        flow.previous_30d_median_capacity.notna() & flow.capacity_thousand_m3d.notna(),
        (flow.capacity_thousand_m3d <= .9*flow.previous_30d_median_capacity).astype(float), np.nan)
    flow["high_util_day"] = np.where(flow.utilization.notna(),
                                      (flow.utilization >= .95).astype(float), np.nan)
    g = flow.groupby(keys+["month"],sort=True)
    m = g.agg(
        valid_days=("capacity_thousand_m3d","count"),
        capacity_sum=("capacity_thousand_m3d","sum"),
        flow_sum=("flow_thousand_m3d","sum"),
        capacity_mean=("capacity_thousand_m3d","mean"),
        flow_mean=("flow_thousand_m3d","mean"),
        capacity_drop_days=("capacity_drop_day",lambda x:x.sum(min_count=1)),
        capacity_drop_observed_days=("capacity_drop_day","count"),
        high_util_days=("high_util_day",lambda x:x.sum(min_count=1)),
    ).reset_index()
    m["calendar_days"] = pd.PeriodIndex(m.month,freq="M").days_in_month
    m["complete_month"] = m.valid_days.eq(m.calendar_days)
    m["utilization"] = m.flow_sum/m.capacity_sum
    m["capacity_bcfd"] = m.capacity_mean*M3K_TO_BCF
    m["flow_bcfd"] = m.flow_mean*M3K_TO_BCF
    m["headroom_bcfd"] = m.capacity_bcfd-m.flow_bcfd
    m = m.drop(columns=["flow_sum","capacity_sum","capacity_mean","flow_mean"])
    return flow, m

def lng_panel(months):
    lng = read("lng_exports.csv")
    kit = lng.loc[lng.Terminal.eq("Kitimat"),["month","Volume (MCF)"]].rename(
        columns={"Volume (MCF)":"kitimat_mcf"})
    assert not kit.month.duplicated().any()
    z = months[["month","calendar_days"]].merge(kit,on="month",how="left")
    first = kit.month.min()
    z.loc[z.month<first,"kitimat_mcf"] = 0
    z["kitimat_exports_bcf"] = z.kitimat_mcf/1e6
    z["kitimat_exports_bcfd"] = z.kitimat_exports_bcf/z.calendar_days
    return z.drop(columns=["calendar_days","kitimat_mcf"]),first

def exact_quarters():
    raw = pd.read_csv(ROOT/"raw_peyto.csv")
    exact_hh = pd.read_csv(ROOT/"raw_monthly.csv")
    exact_hh["quarter"] = pd.PeriodIndex(exact_hh.month,freq="M").asfreq("Q").astype(str)
    exact_hh = exact_hh.groupby("quarter").hh.mean()
    raw["quarter"] = raw.quarter.str.replace(" ","")
    raw["hh_spot_original"] = raw.quarter.map(exact_hh)
    raw["aeco_5a_usd_mmbtu"] = raw.fiveA*GJ_PER_MMBTU/raw.cad_per_usd
    raw["aeco_7a_usd_mmbtu"] = raw.sevenA*GJ_PER_MMBTU/raw.cad_per_usd
    raw["spot_basis"] = raw.aeco_5a_usd_mmbtu-raw.hh_spot_original
    raw["settlement_basis"] = raw.aeco_7a_usd_mmbtu-raw.last_day
    return raw

def qstats(p):
    q = p.copy()
    q["quarter"] = pd.PeriodIndex(q.month,freq="M").asfreq("Q").astype(str)
    q = q.loc[q.quarter.isin(["2025Q3","2026Q3"])]
    rows=[]
    for label,u in q.groupby("quarter"):
        days=u.calendar_days.sum()
        supply=u.production.sum()+u.imports.sum()+u.interprovincial_receipts.sum()
        storage_change=u.closing_storage.iloc[-1]-u.opening_storage.iloc[0]
        known_disposition=(u.exports.sum()+u.deliveries.sum()+u.interprovincial_deliveries.sum()
                           +u.pipeline_fuel.sum()+u.losses_adjustments.sum()+storage_change)
        rows.append(dict(
            quarter=label,days=int(days),
            imports_bcfd=float(u.imports.sum()/days),
            net_interprovincial_outflow_bcfd=float((u.interprovincial_deliveries.sum()-u.interprovincial_receipts.sum())/days),
            pipeline_fuel_bcfd=float(u.pipeline_fuel.sum()/days),
            metering_losses_adjustments_bcfd=float(u.losses_adjustments.sum()/days),
            net_storage_change_bcfd=float(storage_change/days),
            accounting_remainder_bcfd=float((supply-known_disposition)/days),
            production_bcfd=float(u.production.sum()/days),
            domestic_deliveries_bcfd=float(u.deliveries.sum()/days),
            exports_bcfd=float(u.exports.sum()/days),
            net_storage_change_bcf=float(u.closing_storage.iloc[-1]-u.opening_storage.iloc[0]),
            sept_storage_bcf=float(u.closing_storage.iloc[-1]),
            sept_storage_anomaly_bcf=float(u.storage_anomaly_bcf.iloc[-1]),
            kitimat_exports_bcfd=float(u.kitimat_exports_bcf.sum()/days),
            reference_hh_basis=float(u.reference_hh_basis.mean()),
            reference_cad_gj=float(u.alberta_reference_cad_gj.mean()),
        ))
    return pd.DataFrame(rows)

def toll_screen():
    t=read("ngtl_group1_toll.csv").iloc[0]
    border=read("border_exports.csv")
    a=read("monthly_prices.csv")
    month="2026-06"
    p=float(a.loc[a.month.eq(month),"alberta_reference_cad_gj"].iloc[0])
    b=border.loc[border.month.eq(month)&border.Port.eq("Kingsgate")].iloc[0]
    # Monthly demand rate per GJ/day of booked capacity. Illustrate effective
    # cost per flowing GJ; no assumption that system load equals a shipper's load.
    rows=[]
    for load in [1,.75,.5]:
        rows.append({"month":month,"port":"Kingsgate",
                     "alberta_reference_cad_gj":p,
                     "border_export_unit_value_cad_gj":b["Price (CN$/GJ)"],
                     "gross_unmatched_price_difference_cad_gj":b["Price (CN$/GJ)"]-p,
                     "ngtl_average_group1_monthly_demand_toll":float(t.Toll),
                     "assumed_booked_capacity_utilization":load,
                     "effective_ngtl_delivery_charge_cad_gj":float(t.Toll)/(30*load)})
    return pd.DataFrame(rows)

def corr(a,b):
    x=pd.DataFrame({"a":a,"b":b}).dropna()
    return {"n":int(len(x)), "r":float(x.a.corr(x.b))}

def summarize(p,q,pipe,daily,qs,toll,first):
    c = p.loc[p.reference_hh_basis.notna()].copy()
    full = pipe.loc[pipe.complete_month].merge(
        c[["month","reference_hh_basis","alberta_reference_cad_gj","hh_usd_mmbtu"]],on="month")
    # Ex ante descriptive split: one or more >=10% capacity-drop days against the
    # previous 30 valid observations; no claim that a drop is confirmed maintenance.
    split = full.loc[full.capacity_drop_observed_days.eq(full.calendar_days)].copy()
    split["capacity_drop_month"]=split.capacity_drop_days.gt(0)
    records=[]
    for (pipeline,point),x in split.groupby(["pipeline","point"]):
        for flag,z in x.groupby("capacity_drop_month"):
            records.append({
                "pipeline":pipeline,"point":point,"capacity_drop_month":bool(flag),
                "months":len(z),
                "mean_reference_hh_basis":z.reference_hh_basis.mean(),
                "mean_alberta_reference_cad_gj":z.alberta_reference_cad_gj.mean(),
                "mean_capacity_bcfd":z.capacity_bcfd.mean(),
                "mean_flow_bcfd":z.flow_bcfd.mean(),
                "mean_utilization":z.utilization.mean(),
                "median_reference_hh_basis":z.reference_hh_basis.median()
            })
    write(pd.DataFrame(records),"capacity_drop_comparison.csv")
    qproxy=c.assign(quarter=pd.PeriodIndex(c.month,freq="M").asfreq("Q").astype(str))
    qa=qproxy.groupby("quarter").agg(reference_usd_mmbtu=("alberta_reference_usd_mmbtu","mean"),
                                     reference_hh_basis=("reference_hh_basis","mean"),
                                     months=("month","size")).reset_index()
    qa=qa.loc[qa.months.eq(3)].merge(q[["quarter","aeco_5a_usd_mmbtu","spot_basis","settlement_basis",
                                        "hh_spot_original"]],on="quarter")
    qa["reference_minus_5a"]=qa.reference_usd_mmbtu-qa.aeco_5a_usd_mmbtu
    write(qa,"reference_vs_5a.csv")
    # Inventory levels relative to previous five seasonal observations; changes
    # calculated on the full calendar before dropping rows.
    z=c.loc[c.storage_anomaly_bcf.notna()].copy()
    z["basis_change"]=z.reference_hh_basis.diff()
    z["anomaly_change"]=z.storage_anomaly_bcf.diff()
    z["local_reference_change"]=z.alberta_reference_cad_gj.diff()
    recent=qs.set_index("quarter")
    exact=q.set_index("quarter")
    yoy={
      "q3_2026_vs_q3_2025":{k:float(recent.loc["2026Q3",k]-recent.loc["2025Q3",k])
          for k in ["production_bcfd","domestic_deliveries_bcfd","exports_bcfd",
                    "net_storage_change_bcf","sept_storage_bcf","sept_storage_anomaly_bcf",
                    "kitimat_exports_bcfd","reference_hh_basis","reference_cad_gj"]},
      "exact_5a_change":float(exact.loc["2026Q3","aeco_5a_usd_mmbtu"]-exact.loc["2025Q3","aeco_5a_usd_mmbtu"]),
      "exact_hh_change":float(exact.loc["2026Q3","hh_spot_original"]-exact.loc["2025Q3","hh_spot_original"]),
      "exact_spot_basis_change":float(exact.loc["2026Q3","spot_basis"]-exact.loc["2025Q3","spot_basis"]),
      "exact_settlement_basis_change":float(exact.loc["2026Q3","settlement_basis"]-exact.loc["2025Q3","settlement_basis"])
    }
    latest=p.iloc[-1]
    out={
        "snapshot":"2027-01-01",
        "flow_source_rows":int(len(daily)),
        "valid_daily_rows":int(daily.capacity_thousand_m3d.notna().sum()),
        "pipeline_points":int(daily[["pipeline","point"]].drop_duplicates().shape[0]),
        "complete_monthly_pipeline_records":int(pipe.complete_month.sum()),
        "dates":{"physical_first":p.month.min(),"physical_last":p.month.max(),
                 "paired_reference_first":c.month.min(),"paired_reference_last":c.month.max(),
                 "pipeline_first":daily.date.min(),"pipeline_last":daily.date.max(),
                 "first_reported_kitimat_export":first},
        "paired_reference_months":int(len(c)),
        "overlap_reference_vs_exact_5a":{"n":len(qa),
            "mae_usd_mmbtu":float(qa.reference_minus_5a.abs().mean()),
            "bias_usd_mmbtu":float(qa.reference_minus_5a.mean()),
            "r":float(qa.reference_usd_mmbtu.corr(qa.aeco_5a_usd_mmbtu))},
        "storage_level_correlation_with_reference_basis":corr(z.storage_anomaly_bcf,z.reference_hh_basis),
        "storage_level_correlation_with_local_reference_cad_gj":corr(z.storage_anomaly_bcf,z.alberta_reference_cad_gj),
        "storage_change_correlation_with_reference_basis_change":corr(z.anomaly_change,z.basis_change),
        "storage_change_correlation_with_local_reference_change":corr(z.anomaly_change,z.local_reference_change),
        "liquefied_exports_and_production":yoy,
        "latest":{"month":latest.month,"storage_bcf":float(latest.closing_storage),
                  "storage_anomaly_bcf":float(latest.storage_anomaly_bcf),
                  "kitimat_export_bcfd":float(latest.kitimat_exports_bcfd)},
        "toll_screen":toll.to_dict(orient="records"),
    }
    (OUT/"summary.json").write_text(json.dumps(out,indent=2)+"\n")
    return out

def figures(p,q,pipe,qs,toll):
    plt.rcParams.update({"font.family":"DejaVu Sans","font.size":10,"axes.spines.top":False,
                         "axes.spines.right":False,"axes.labelcolor":"#253343",
                         "axes.titleweight":"semibold","axes.grid":True,"grid.alpha":.19,
                         "figure.facecolor":"white","axes.facecolor":"white",
                         "savefig.facecolor":"white"})
    blue, teal, red, gray, amber="#24558a","#00897b","#ba5253","#5b6776","#d9972b"
    dt=lambda x:pd.to_datetime(x+"-01")
    def fin(fig,name):
        fig.tight_layout(pad=2.0)
        fig.savefig(OUT/name,dpi=140,bbox_inches="tight")
        plt.close(fig)

    fig,axes=plt.subplots(2,1,figsize=(11.5,6.5),sharex=True)
    x=dt(p.month)
    axes[0].plot(x,p.hh_usd_mmbtu,color=gray,label="Henry Hub spot")
    axes[0].plot(x,p.alberta_reference_usd_mmbtu,color=blue,label="Alberta royalty reference")
    axes[0].set_ylabel("USD/MMBtu"); axes[0].legend(loc="upper left",frameon=False,ncol=2)
    axes[0].set_title("Alberta reference price and Henry Hub")
    axes[1].plot(x,p.reference_hh_basis,color=blue,label="Monthly reference-price differential")
    qq=pd.PeriodIndex(q.quarter,freq="Q").end_time.normalize()
    axes[1].scatter(qq,q.spot_basis,color=teal,s=27,label="Quarterly AECO 5A basis",zorder=5)
    axes[1].axhline(0,color=gray,lw=.8); axes[1].set_ylabel("USD/MMBtu")
    axes[1].legend(loc="lower left",frameon=False)
    axes[1].set_title("Regional price gap (reference series is not AECO 5A)")
    fin(fig,"01_basis.png")

    fig,axes=plt.subplots(3,1,figsize=(11.5,8.3),sharex=True)
    for ax,point in zip(axes,["East Gate","West Gate","Upstream of James River"]):
        d=pipe.loc[pipe.point.eq(point)&pipe.complete_month&pipe.month.ge("2020-01")]
        ax.plot(dt(d.month),d.capacity_bcfd,color=gray,lw=1.6,label="Reported capacity")
        ax.plot(dt(d.month),d.flow_bcfd,color=blue,lw=1.5,label="Throughput")
        ax.fill_between(dt(d.month),d.capacity_bcfd,d.flow_bcfd,
                        where=(d.capacity_bcfd>=d.flow_bcfd),color=teal,alpha=.12)
        ax.set_title("NGTL — "+point); ax.set_ylabel("Bcf/d")
        ax.legend(loc="lower left",frameon=False,ncol=2)
    fin(fig,"02_pipeline_capacity.png")

    fig,axes=plt.subplots(2,1,figsize=(11.5,6.2),sharex=True)
    d=p.loc[p.month.ge("2020-01")]
    axes[0].plot(dt(d.month),d.closing_storage,color=blue,label="Alberta + BC + Saskatchewan")
    axes[0].plot(dt(d.month),d.storage_normal_bcf,color=gray,ls="--",label="Prior five-year same-month mean")
    axes[0].set_ylabel("Bcf");axes[0].set_title("Western provincial natural gas storage")
    axes[0].legend(frameon=False,ncol=2)
    dd=d.loc[d.storage_anomaly_bcf.notna()]
    axes[1].bar(dt(dd.month),dd.storage_anomaly_bcf,width=21,
                color=np.where(dd.storage_anomaly_bcf>=0,blue,teal),alpha=.75)
    axes[1].set_ylabel("Storage anomaly (Bcf)")
    ax=axes[1].twinx(); ax.spines["right"].set_visible(True)
    ax.plot(dt(dd.month),dd.reference_hh_basis,color=red,lw=1.5)
    ax.set_ylabel("Alberta reference − HH (USD/MMBtu)",color=red);ax.grid(False)
    axes[1].set_title("Storage excess and regional price gaps")
    fin(fig,"03_storage.png")

    fig,axes=plt.subplots(2,1,figsize=(11.5,6.7),sharex=True)
    d=p.loc[p.month.ge("2024-01")]
    xx=dt(d.month)
    axes[0].plot(xx,d.production_bcfd,color=blue,label="Marketable production")
    axes[0].plot(xx,d.consumer_deliveries_bcfd,color=teal,label="Deliveries to consumers")
    axes[0].set_ylabel("Bcf/d");axes[0].legend(frameon=False,ncol=2)
    axes[0].set_title("Alberta, British Columbia and Saskatchewan: gas flows")
    axes[1].bar(xx,d.kitimat_exports_bcfd,width=22,color=teal,alpha=.8,label="Kitimat LNG shipments")
    axes[1].set_ylabel("Gas-equivalent Bcf/d");axes[1].set_title("Reported Kitimat LNG exports")
    axes[1].axvline(pd.Timestamp("2025-06-01"),ls="--",color=gray,lw=1)
    axes[1].legend(frameon=False)
    fin(fig,"04_lng_and_balances.png")

    fig,ax=plt.subplots(figsize=(9.5,4.3))
    labels=["100%","75%","50%"]
    charges=toll.effective_ngtl_delivery_charge_cad_gj
    bars=ax.bar(labels,charges,color=[blue,teal,amber],width=.55)
    ax.bar_label(bars,fmt="%.3f",padding=4)
    ax.axhline(float(toll.gross_unmatched_price_difference_cad_gj.iloc[0]),color=red,lw=1.5,
               label="Observed border value − reference price (unmatched)")
    ax.set_ylabel("CAD/GJ");ax.set_xlabel("Assumed utilization of a shipper's booked capacity")
    ax.set_title("June 2026: effective NGTL Group 1 average delivery charge")
    ax.set_ylim(0,.58);ax.legend(loc="upper left",frameon=False)
    fin(fig,"05_transport_cost.png")

    fig,axes=plt.subplots(1,2,figsize=(11.5,4.4),sharex=True)
    d=p.dropna(subset=["storage_anomaly_bcf","reference_hh_basis"])
    for ax,var,ylab,color in zip(axes,["alberta_reference_cad_gj","reference_hh_basis"],
                     ["Alberta reference (CAD/GJ)","Reference − HH (USD/MMBtu)"],[blue,teal]):
        ax.scatter(d.storage_anomaly_bcf,d[var],s=22,color=color,alpha=.7)
        ax.set_xlabel("Storage anomaly (Bcf)");ax.set_ylabel(ylab)
        ax.set_title(f"r = {d.storage_anomaly_bcf.corr(d[var]):.2f} | {len(d)} months")
    fig.suptitle("Inventory pressure is clearer in the local price than the cross-hub basis",
                 y=1.01,fontweight="semibold")
    fin(fig,"06_storage_price_relationship.png")


def main():
    OUT.mkdir(exist_ok=True)
    verify_inputs()
    p=price_panel().merge(province_panel(),on="month",validate="1:1")
    daily,pipe=pipeline_panel()
    lng,first=lng_panel(p)
    p=p.merge(lng,on="month",validate="1:1")
    q=exact_quarters()
    qs=qstats(p)
    # Calendar-year injection season April-October; physically measured stock
    # change, not a forward curve or a locked storage return.
    season=[]
    for y in range(2016,2027):
        x=p.loc[p.month.between(f"{y}-04",f"{y}-10")]
        if len(x)==7:
            season.append({"year":y,"march_end_storage_bcf":float(x.opening_storage.iloc[0]),
                           "october_end_storage_bcf":float(x.closing_storage.iloc[-1]),
                           "net_refill_bcf":float(x.closing_storage.iloc[-1]-x.opening_storage.iloc[0]),
                           "net_refill_bcfd":float((x.closing_storage.iloc[-1]-x.opening_storage.iloc[0])/x.calendar_days.sum())})
    write(pd.DataFrame(season),"storage_refill_seasons.csv")
    toll=toll_screen()
    write(p,"monthly_panel.csv");write(pipe,"pipeline_monthly.csv")
    write(q,"quarterly_5a_7a.csv");write(qs,"q3_flow_comparison.csv")
    write(toll,"transport_cost_screen.csv")
    result=summarize(p,q,pipe,daily,qs,toll,first)
    figures(p,q,pipe,qs,toll)
    print(json.dumps(result,indent=2))

if __name__=="__main__":
    main()
