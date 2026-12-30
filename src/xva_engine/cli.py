"""CLI for Counterparty CVA/PFE/XVA Engine."""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Optional, Sequence

from .engine import SwapXVASpec, compute_swap_xva
from .lm_studio import generate_xva_desk_memo
from .report import generate_html_report


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Monte Carlo Counterparty Credit Risk: EPE, 95% PFE, CVA & DVA")
    parser.add_argument("--paths", type=int, default=600)
    parser.add_argument("--report", type=Path, default=None)
    parser.add_argument("--lm-studio", action="store_true", help="Generate XVA credit memo via local LM Studio")
    parser.add_argument("--lm-studio-url", default="http://localhost:1234/v1")
    parser.add_argument("--model", default="local-model")
    args = parser.parse_args(argv)

    res = compute_swap_xva(SwapXVASpec(), n_paths=args.paths)
    print(f"=== Counterparty XVA Engine ($10M 5Y IRS, {args.paths} MC paths) ===")
    print(f"  EPE=${res.epe:,.0f} | Peak 95% PFE=${res.max_pfe95:,.0f} | CVA=${res.cva:,.0f} ({res.cva_bps:.2f} bps) | DVA=${res.dva:,.0f} | Bilateral=${res.bilateral_cva:,.0f}")
    if args.lm_studio:
        memo = generate_xva_desk_memo(res, base_url=args.lm_studio_url, model=args.model)
        print(f"\n[{memo.source} | {memo.model}]\n{memo.memo}")
    if args.report is not None:
        generate_html_report(res, output_path=args.report)
        print(f"Saved HTML report to {args.report}")
    return 0
