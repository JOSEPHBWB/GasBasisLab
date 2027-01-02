"""Render the Markdown report as plain, responsive HTML (optional Pandoc)."""
from pathlib import Path
import shutil
import subprocess

BASE = Path(__file__).resolve().parent
CSS = """
body{max-width:1080px;margin:42px auto;padding:0 24px;font:16px/1.65 system-ui,sans-serif;color:#192230;background:#fff}
h1{font-size:32px;line-height:1.2}h2{margin-top:40px;padding-bottom:7px;border-bottom:1px solid #dbe1e8}
h3{margin-top:26px}img{max-width:100%;height:auto}figure{margin:22px 0}figcaption{font-size:13px;color:#586577}
table{border-collapse:collapse;font-size:14px;width:100%;margin:18px 0;font-variant-numeric:tabular-nums}
th,td{padding:9px 12px;border-bottom:1px solid #dee4eb;text-align:right}th:first-child,td:first-child{text-align:left}
th{background:#f0f3f7}.table-wrap{overflow-x:auto}a{color:#215ec9}
@media(max-width:640px){body{margin:20px auto;padding:0 14px;font-size:15px}table{min-width:520px}}
"""
def main():
    pandoc=shutil.which("pandoc")
    if not pandoc:
        raise SystemExit("Install Pandoc, or read REPORT.md directly.")
    # From physical/REPORT.md; paths in HTML in physical/outputs/ must point up.
    import re
    body=subprocess.run([pandoc,"--from=gfm","--to=html5","REPORT.md"],cwd=BASE,
                        check=True,capture_output=True,text=True).stdout
    body=re.sub(r'(href|src)="(?!https?://|#)([^"]+)"',
                lambda m: m.group(1)+'="../'+m.group(2)+'"',body)
    body=body.replace("<table>",'<div class="table-wrap"><table>').replace("</table>","</table></div>")
    html=('<!doctype html><html lang="en"><head><meta charset="utf-8">'
          '<meta name="viewport" content="width=device-width,initial-scale=1">'
          '<title>GasBasisLab | Western Canadian natural gas</title>'
          f'<style>{CSS}</style></head><body>{body}</body></html>\n')
    (BASE/"outputs/GasBasisLab_Report.html").write_text(html,encoding="utf-8")

if __name__=="__main__":
    main()
