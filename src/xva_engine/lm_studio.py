"""Zero-dependency local LM Studio Counterparty Credit Risk (CCR) & XVA Desk Brief generator."""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from dataclasses import dataclass

from .engine import XVAResult


@dataclass(frozen=True)
class XVADeskMemo:
    """Structured XVA / Counterparty Credit Risk memo from local LM Studio or offline fallback."""

    source: str
    model: str
    memo: str


def _offline_fallback(res: XVAResult) -> str:
    cva_tier = (
        "ELEVATED CVA CHARGE — REQUIRE CSA COLLATERAL / IM"
        if res.cva_bps >= 10.0
        else "MODERATE COUNTERPARTY RISK — STANDARD CREDIT LIMIT"
    )
    peak_idx = res.pfe95_profile.index(res.max_pfe95)
    peak_t = res.time_grid[peak_idx]
    return (
        f"Counterparty Credit Risk & XVA Desk Memo (Deterministic Offline Fallback) — {cva_tier}\n"
        f"- Exposure Profile: EPE=${res.epe:,.0f}, Peak 95% PFE=${res.max_pfe95:,.0f} occurring at t={peak_t:.2f}Y "
        f"(classic IRS diffusion vs amortization hump).\n"
        f"- Valuation Adjustments: Unilateral CVA=${res.cva:,.0f} ({res.cva_bps:.2f} bps of notional), "
        f"DVA=${res.dva:,.0f}, Bilateral CVA=${res.bilateral_cva:+,.0f}.\n"
        f"- Credit Mitigation: Evaluate daily Variation Margin CSA, ISDA SIMM Initial Margin, or central clearing (LCH/CME).\n"
        f"- Wrong-Way Risk Check: Stress-test correlation between counterparty credit spreads and interest rates."
    )


def generate_xva_desk_memo(
    res: XVAResult,
    base_url: str = "http://localhost:1234/v1",
    model: str = "local-model",
    timeout: float = 15.0,
) -> XVADeskMemo:
    """Call local LM Studio OpenAI-compatible API for an XVA credit-risk brief, with offline fallback."""
    url = base_url.rstrip("/") + "/chat/completions"
    prompt = (
        "You are a Counterparty Credit Risk & XVA Desk Quant. Write a concise 4-bullet credit & CSA mitigation memo:\n"
        f"EPE=${res.epe:,.0f}, Peak 95% PFE=${res.max_pfe95:,.0f}\n"
        f"Unilateral CVA=${res.cva:,.0f} ({res.cva_bps:.2f} bps), DVA=${res.dva:,.0f}, Bilateral CVA=${res.bilateral_cva:,.0f}"
    )
    payload = json.dumps(
        {
            "model": model,
            "messages": [
                {"role": "system", "content": "You are a senior XVA & Counterparty Credit Risk Quant."},
                {"role": "user", "content": prompt},
            ],
            "temperature": 0.2,
            "max_tokens": 350,
        }
    ).encode("utf-8")
    req = urllib.request.Request(url, data=payload, headers={"Content-Type": "application/json"}, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        content = data["choices"][0]["message"]["content"].strip()
        return XVADeskMemo(source="lm_studio", model=data.get("model", model), memo=content)
    except (urllib.error.URLError, TimeoutError, KeyError, IndexError, ValueError, OSError):
        return XVADeskMemo(source="offline_fallback", model="deterministic-xva-desk", memo=_offline_fallback(res))
