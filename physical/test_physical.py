import hashlib
import json
import unittest
from pathlib import Path
import pandas as pd
import numpy as np
import analyze

BASE=Path(__file__).resolve().parent
DATA=BASE/"data"
OUT=BASE/"outputs"

class PhysicalSnapshotTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.p=pd.read_csv(OUT/"monthly_panel.csv")
        cls.q=pd.read_csv(OUT/"quarterly_5a_7a.csv")
        cls.pipe=pd.read_csv(OUT/"pipeline_monthly.csv")
        cls.q3=pd.read_csv(OUT/"q3_flow_comparison.csv").set_index("quarter")
        cls.summary=json.loads((OUT/"summary.json").read_text())

    def test_input_hashes(self):
        analyze.verify_inputs()

    def test_snapshot_dates(self):
        self.assertEqual(self.p.month.tolist(),pd.period_range("2016-01","2026-10",freq="M").astype(str).tolist())
        self.assertEqual(self.p.reference_hh_basis.notna().sum(),118)
        self.assertTrue(self.p.loc[self.p.month.lt("2017-01"),"reference_hh_basis"].isna().all())

    def test_price_conversion(self):
        p=self.p.dropna(subset=["reference_hh_basis"])
        np.testing.assert_allclose(p.alberta_reference_usd_mmbtu,p.alberta_reference_cad_gj*1.055056/p.cad_per_usd,atol=1e-7)
        np.testing.assert_allclose(p.reference_hh_basis,p.alberta_reference_usd_mmbtu-p.hh_usd_mmbtu,atol=1e-7)

    def test_original_5a_basis(self):
        np.testing.assert_allclose(self.q.spot_basis.round(3),
          [-.284,-1.223,-1.611,-1.388,-2.639,-1.967,-2.567,-2.151,-3.331,-1.772,-1.757])
        np.testing.assert_allclose(self.q.settlement_basis.round(3),
          [-.893,-.991,-1.494,-1.749,-2.238,-1.946,-2.350,-1.871,-3.224,-1.810,-1.849])

    def test_daily_flow_unique_coverage(self):
        f=pd.read_csv(DATA/"flow_daily.csv.gz")
        self.assertEqual(len(f),27482)
        self.assertFalse(f.duplicated(["date","pipeline","point"]).any())
        self.assertEqual(f.groupby(["pipeline","point"]).size().unique().tolist(),[3926])
        self.assertEqual(self.pipe.complete_month.sum(),903)

    def test_utilization_reconstruction(self):
        f=pd.read_csv(DATA/"flow_daily.csv.gz")
        f=f[(f.point=="East Gate")&f.date.str.startswith("2026-09")]
        r=self.pipe[(self.pipe.point=="East Gate")&(self.pipe.month=="2026-09")].iloc[0]
        self.assertAlmostEqual(r.utilization,f.flow_thousand_m3d.sum()/f.capacity_thousand_m3d.sum(),places=7)
        self.assertEqual(r.valid_days,30)
        self.assertEqual(r.high_util_days,18)

    def test_storage_normal(self):
        s=self.p.set_index("month").closing_storage
        row=self.p[self.p.month.eq("2026-10")].iloc[0]
        normal=np.mean([s[f"{y}-10"] for y in range(2021,2026)])
        self.assertAlmostEqual(row.storage_anomaly_bcf,row.closing_storage-normal,places=6)
        self.assertTrue(self.p[self.p.month.lt("2021-01")].storage_anomaly_bcf.isna().all())

    def test_lng_first_and_unit_conversion(self):
        rows=pd.read_csv(DATA/"lng_exports.csv")
        k=rows[rows.Terminal.eq("Kitimat")]
        self.assertEqual(k.month.min(),"2025-06")
        self.assertTrue(self.p[self.p.month.lt("2025-06")].kitimat_exports_bcfd.eq(0).all())
        oct=self.p[self.p.month.eq("2026-10")].iloc[0]
        self.assertAlmostEqual(oct.kitimat_exports_bcfd,k.loc[k.month.eq("2026-10"),"Volume (MCF)"].iloc[0]/1e6/31,places=7)

    def test_q3_production_and_lng_change(self):
        a=self.q3.loc["2026Q3"]-self.q3.loc["2025Q3"]
        self.assertAlmostEqual(a.production_bcfd,1.25888879,places=7)
        self.assertAlmostEqual(a.kitimat_exports_bcfd,.73675558,places=7)
        self.assertAlmostEqual(a.net_storage_change_bcf,7.49391354,places=6)

    def test_toll_units(self):
        t=pd.read_csv(OUT/"transport_cost_screen.csv")
        np.testing.assert_allclose(t.effective_ngtl_delivery_charge_cad_gj,6.58/(30*t.assumed_booked_capacity_utilization),atol=1e-7)
        self.assertTrue(t.gross_unmatched_price_difference_cad_gj.eq(.48).all())

    def test_missing_processing_not_imputed(self):
        self.assertTrue(self.p.processing.isna().all())
        self.assertTrue(self.q3.accounting_remainder_bcfd.notna().all())

    def test_frozen_outlook_blob(self):
        raw=(BASE.parent/"Trading_Outlook.md").read_bytes()
        gitblob=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
        self.assertEqual(gitblob,"b5fc55c405210a4263dad3a8010d7c6e6bd14959")

if __name__=="__main__":
    unittest.main()
