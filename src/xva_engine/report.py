"""Warm editorial HTML + SVG report for Counterparty CVA/PFE/XVA Engine."""

from __future__ import annotations

from pathlib import Path
from typing import Optional

from .engine import XVAResult


def _exposure_svg(res: XVAResult) -> str:
    w, h = 760, 270
    pad_l, pad_r, pad_t, pad_b = 72, 24, 24, 40
    max_t = res.time_grid[-1] or 1.0
    max_e = max(max(res.pfe95_profile), 1.0) * 1.08

    def sx(t: float) -> float:
        return pad_l + (t / max_t) * (w - pad_l - pad_r)

    def sy(e: float) -> float:
        return pad_t + (1.0 - e / max_e) * (h - pad_t - pad_b)

    pfe_pts = " ".join(f"{sx(t):.1f},{sy(e):.1f}" for t, e in zip(res.time_grid, res.pfe95_profile))
    ee_pts = " ".join(f"{sx(t):.1f},{sy(e):.1f}" for t, e in zip(res.time_grid, res.ee_profile))
    return (
        f'<svg viewBox="0 0 {w} {h}" width="100%" xmlns="http://www.w3.org/2000/svg">'
        f'<rect width="{w}" height="{h}" rx="12" fill="#fffcf8" stroke="#efd8c2"/>'
        f'<polyline points="{pfe_pts}" fill="none" stroke="#c2410c" stroke-width="2.6" stroke-dasharray="5,3"/>'
        f'<polyline points="{ee_pts}" fill="none" stroke="#15803d" stroke-width="2.8"/>'
        f'<text x="80" y="18" font-size="12" fill="#c2410c" font-weight="700">--- 95% PFE</text>'
        f'<text x="180" y="18" font-size="12" fill="#15803d" font-weight="700">— Expected Exposure (EE)</text>'
        f'<text x="{w / 2:.1f}" y="{h - 10}" text-anchor="middle" font-size="12" fill="#6b5545">Swap Maturity Profile (0 to {max_t:.0f}Y) — Classic Hump-Shaped IRS Exposure</text>'
        f'</svg>'
    )


def generate_html_report(res: XVAResult, output_path: Optional[Path] = None) -> str:
    html = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="UTF-8"><title>Counterparty CVA, DVA &amp; PFE Exposure Report</title>
<style>
body{{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;background:linear-gradient(135deg,#fdfaf5,#fff4e6,#fae8d0);color:#3d2b1f;margin:0;padding:32px;}}
.wrap{{max-width:960px;margin:0 auto;background:#fffcf8;border:1px solid #efd8c2;border-radius:18px;padding:32px;}}
h1{{color:#7c2d12;margin-top:0;}} h2{{color:#9a3412;border-bottom:1px solid #efd8c2;padding-bottom:6px;}}
.kpis{{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin:18px 0;}}
.kpi{{background:#fff7ed;border:1px solid #fed7aa;border-radius:12px;padding:14px;}}
.kpi .lbl{{font-size:12px;color:#7c2d12;text-transform:uppercase;}} .kpi .val{{font-size:21px;font-weight:700;color:#c2410c;margin-top:4px;}}
</style></head><body><div class="wrap">
<h1>Counterparty Credit Risk: EPE, 95% PFE, CVA &amp; DVA Report</h1>
<div class="kpis">
  <div class="kpi"><div class="lbl">Unilateral CVA</div><div class="val">${res.cva:,.0f}</div></div>
  <div class="kpi"><div class="lbl">Bilateral CVA</div><div class="val">${res.bilateral_cva:,.0f}</div></div>
  <div class="kpi"><div class="lbl">Peak 95% PFE</div><div class="val">${res.max_pfe95:,.0f}</div></div>
  <div class="kpi"><div class="lbl">CVA Spread</div><div class="val">{res.cva_bps:.2f} bps</div></div>
</div>
<h2>Hump-Shaped IRS Exposure Profile (EE vs 95% PFE)</h2>
{_exposure_svg(res)}
</div></body></html>"""
    if output_path is not None:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(html, encoding="utf-8")
    return html
