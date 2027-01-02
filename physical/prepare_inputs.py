"""Download the documented public sources and extract the small analysis snapshots.

The checked-in inputs are a frozen 2027-01-01 retrieval. Run with --cache to
reproduce extraction from the original files; --download fetches revised data.
"""
from pathlib import Path
from io import StringIO
import argparse
import hashlib
import json
import subprocess
import zipfile
import pandas as pd

BASE = Path(__file__).resolve().parent
DATA = BASE / "data"
START, END = "2016-01", "2026-10"
SOURCES = {
    "statcan.zip": "https://www150.statcan.gc.ca/n1/tbl/csv/25100086-eng.zip",
    "ab_ref.html": "https://www.alberta.ca/alberta-natural-gas-reference-price",
    "hh.csv": "https://fred.stlouisfed.org/graph/fredgraph.csv?id=MHHNGSP",
    "fx.csv": "https://www.bankofcanada.ca/valet/observations/FXUSDCAD/csv?start_date=2006-01-01&end_date=2026-12-31",
    "ngtl.csv": "https://www.cer-rec.gc.ca/open/energy/throughput-capacity/ngtl-throughput-and-capacity.csv",
    "foothills.csv": "https://www.cer-rec.gc.ca/open/energy/throughput-capacity/foothills-throughput-and-capacity.csv",
    "alliance.csv": "https://www.cer-rec.gc.ca/open/energy/throughput-capacity/alliance-throughput-and-capacity.csv",
    "westcoast.csv": "https://www.cer-rec.gc.ca/open/energy/throughput-capacity/westcoast-throughput-and-capacity.csv",
    "flow_dictionary.csv": "https://www.cer-rec.gc.ca/open/energy/throughput-capacity/natural-gas-data-dictionary.csv",
    "gas_exports.csv": "https://www.cer-rec.gc.ca/open/imports-exports/natural-gas-exports-monthly.csv",
    "lng_exports.csv": "https://www.cer-rec.gc.ca/open/imports-exports/liquefied-natural-gas-exports-monthly.csv",
    "lng_dictionary.csv": "https://www.cer-rec.gc.ca/open/imports-exports/liquefied-natural-gas-exports-and-imports-data-dictionary.csv",
    "ngtl-tolls.csv": "https://www.cer-rec.gc.ca/open/tolls/ngtl-tolls.csv",
    "tolls_dictionary.csv": "https://www.cer-rec.gc.ca/open/tolls/tolls-data-dictionary.csv",
}
POINTS = {
    "ngtl": ["East Gate", "West Gate", "Upstream of James River"],
    "foothills": ["Kingsgate", "Monchy"],
    "alliance": ["Border"],
    "westcoast": ["Huntingdon Export"],
}
PROVINCES = ["Alberta", "British Columbia", "Saskatchewan"]
PHYSICAL = {
    "Opening inventory, storage": "opening_storage",
    "Closing  inventory, storage": "closing_storage",
    "Inventory change, storage": "storage_change",
    "Injections to storage, disposition": "injections",
    "Withdrawals from storage, supply": "withdrawals",
    "Storage adjustments": "storage_adjustments",
    "Marketable production, supply": "production",
    "Total imports, supply": "imports",
    "Total exports, disposition": "exports",
    "Residential consumption": "residential",
    "Commercial consumption": "commercial",
    "Industrial consumption": "industrial",
    "Total deliveries to consumers, disposition": "deliveries",
    "Deliveries to natural gas processing plants, disposition": "processing",
    "Pipeline fuel, disposition": "pipeline_fuel",
    "Metering differences, line losses and adjustments, disposition": "losses_adjustments",
    "Receipts from other provinces, supply": "interprovincial_receipts",
    "Deliveries to other provinces, disposition": "interprovincial_deliveries",
}

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def save(df, name, **kwargs):
    df.to_csv(DATA / name, index=False, float_format="%.10g", **kwargs)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--cache", type=Path, default=BASE.parent / "tmp")
    parser.add_argument("--download", action="store_true")
    parser.add_argument("--snapshot-label", default="2027-01-01 local retrieval")
    args = parser.parse_args()
    cache = args.cache
    cache.mkdir(parents=True, exist_ok=True)
    DATA.mkdir(exist_ok=True)
    if args.download:
        from concurrent.futures import ThreadPoolExecutor
        def download(pair):
            file, url = pair
            subprocess.run(["curl", "--fail", "--location", "--silent", "--show-error",
                            "--max-time", "120", url, "-o", str(cache/file)], check=True)
        with ThreadPoolExecutor(max_workers=4) as pool:
            list(pool.map(download, SOURCES.items()))

    # Statistics Canada: retain provincial rows and original thousands of cubic metres.
    with zipfile.ZipFile(cache/"statcan.zip") as z:
        stat = pd.read_csv(z.open("25100086.csv"), low_memory=False)
    stat = stat.loc[
        stat.GEO.isin(PROVINCES) & stat["Unit of measure"].eq("Cubic metres")
        & stat["Supply and disposition"].isin(PHYSICAL)
        & stat.REF_DATE.between(START, END)
    ].copy()
    assert stat.SCALAR_FACTOR.eq("thousands").all()
    stat["variable"] = stat["Supply and disposition"].map(PHYSICAL)
    assert not stat.duplicated(["REF_DATE", "GEO", "variable"]).any()
    stat = stat[["REF_DATE", "GEO", "variable", "VALUE", "STATUS", "VECTOR"]]
    stat.columns = ["month", "province", "variable", "value_thousand_m3", "status", "vector"]
    save(stat.sort_values(["month", "province", "variable"]), "statcan_provinces.csv.gz",
         compression={"method":"gzip","mtime":0})

    # Separate Alberta royalty reference price; it is not the AECO 5A index.
    table = next(t for t in pd.read_html(cache/"ab_ref.html") if
                 "Year" in t.columns and 2026 in t["Year"].values)
    price = table.melt(id_vars="Year", var_name="monthname", value_name="alberta_reference_cad_gj")
    price["month"] = pd.to_datetime(
        price.Year.astype(str) + "-" + price.monthname.astype(str), format="%Y-%B"
    ).dt.strftime("%Y-%m")
    price = price.loc[price.month.between(START, END), ["month","alberta_reference_cad_gj"]]
    price["alberta_reference_cad_gj"] = pd.to_numeric(price.alberta_reference_cad_gj)
    hh = pd.read_csv(cache/"hh.csv")
    hh["month"] = hh.observation_date.str[:7]
    hh = hh[["month","MHHNGSP"]].rename(columns={"MHHNGSP":"hh_usd_mmbtu"})
    fx_text = (cache/"fx.csv").read_text(encoding="utf-8-sig")
    fx = pd.read_csv(StringIO(fx_text.split('"OBSERVATIONS"', 1)[1].strip()))
    fx["month"] = fx.date.str[:7]
    fx["FXUSDCAD"] = pd.to_numeric(fx.FXUSDCAD, errors="coerce")
    fxm = fx.groupby("month").FXUSDCAD.agg(cad_per_usd="mean", fx_days="count").reset_index()
    price = price.merge(hh, on="month", how="left", validate="1:1")
    price = price.merge(fxm, on="month", how="left", validate="1:1")
    save(price.sort_values("month"), "monthly_prices.csv")

    # Source files are retained by the regulator. Preserve all daily records from
    # 2016-01 through 2026-09 for the fixed key-point list (not the complete system).
    blocks = []
    for pipe, points in POINTS.items():
        df = pd.read_csv(cache/f"{pipe}.csv")
        df = df.loc[df["Key Point"].isin(points) & df.Date.between("2016-01-01","2026-09-30")]
        block = df[["Date","Key Point","Capacity (1000 m3/d)","Throughput (1000 m3/d)"]].copy()
        block.columns = ["date","point","capacity_thousand_m3d","flow_thousand_m3d"]
        block["pipeline"] = pipe
        assert not block.duplicated(["date","point"]).any()
        blocks.append(block)
    flow = pd.concat(blocks).sort_values(["pipeline","point","date"])
    save(flow, "flow_daily.csv.gz", compression={"method":"gzip","mtime":0})

    lng = pd.read_csv(cache/"lng_exports.csv")
    lng["month"] = pd.to_datetime(lng.Period, format="%m/%d/%Y").dt.strftime("%Y-%m")
    lng = lng.loc[lng.Flow.eq("Exports") & lng.Terminal.isin(["Kitimat","Total"]) &
                  lng.month.between(START, END)]
    save(lng[["month","Terminal","Volume (MCF)","Volume (10^3 m3)"]].sort_values(["month","Terminal"]),
         "lng_exports.csv")
    border = pd.read_csv(cache/"gas_exports.csv")
    border["month"] = pd.to_datetime(border.Period, format="%m/%d/%Y").dt.strftime("%Y-%m")
    border = border.loc[border.Flow.eq("Exports") &
                        border.Port.isin(["Kingsgate","Monchy","Huntingdon"]) &
                        border.month.between(START,END)]
    save(border[["month","Port","Volume (MCF)","Price (CN$/GJ)","Price (US$/MMBTU)"]]
         .sort_values(["month","Port"]), "border_exports.csv")
    toll = pd.read_csv(cache/"ngtl-tolls.csv")
    toll = toll.loc[toll.Date.eq("2026-06-01") & toll.Path.eq("Group 1") &
                    toll.Service.eq("Average FT-D")].copy()
    assert len(toll)==1
    save(toll, "ngtl_group1_toll.csv")
    for f in ["flow_dictionary.csv","lng_dictionary.csv","tolls_dictionary.csv"]:
        (DATA/f).write_bytes((cache/f).read_bytes())
    sources = {"snapshot":args.snapshot_label, "date_ceiling":END,
               "sources": {f: {"url":url,"original_sha256":sha(cache/f)}
                           for f,url in SOURCES.items()},
               "prepared_inputs": {p.name:sha(p) for p in sorted(DATA.iterdir())
                                   if p.is_file() and p.name!="sources.json"}}
    (DATA/"sources.json").write_text(json.dumps(sources,indent=2)+"\n")

if __name__ == "__main__":
    main()
