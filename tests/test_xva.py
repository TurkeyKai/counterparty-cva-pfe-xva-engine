"""Unit tests for xva_engine."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

from xva_engine import SwapXVASpec, compute_swap_xva, generate_html_report, generate_xva_desk_memo
from xva_engine.cli import main as cli_main


class TestXVAEngine(unittest.TestCase):
    def test_exposure_starts_and_ends_at_zero_with_hump(self) -> None:
        res = compute_swap_xva(SwapXVASpec(), n_paths=400, seed=42)
        self.assertAlmostEqual(res.ee_profile[0], 0.0, places=6)
        self.assertAlmostEqual(res.ee_profile[-1], 0.0, places=6)
        self.assertGreater(max(res.ee_profile), 0.0)
        self.assertGreater(res.max_pfe95, max(res.ee_profile))

    def test_higher_counterparty_hazard_increases_cva(self) -> None:
        low = compute_swap_xva(SwapXVASpec(cpty_hazard=0.01), n_paths=400, seed=7)
        high = compute_swap_xva(SwapXVASpec(cpty_hazard=0.06), n_paths=400, seed=7)
        self.assertGreater(high.cva, low.cva)

    def test_bilateral_cva_equals_cva_minus_dva(self) -> None:
        res = compute_swap_xva(SwapXVASpec(), n_paths=400, seed=9)
        self.assertAlmostEqual(res.bilateral_cva, res.cva - res.dva, places=6)
        self.assertGreater(res.cva, res.dva)  # cpty_hazard (2.5%) > own_hazard (1.0%)

    def test_higher_rate_vol_widens_pfe95(self) -> None:
        calm = compute_swap_xva(SwapXVASpec(rate_vol=0.006), n_paths=400, seed=11)
        vol = compute_swap_xva(SwapXVASpec(rate_vol=0.022), n_paths=400, seed=11)
        self.assertGreater(vol.max_pfe95, calm.max_pfe95)

    def test_invalid_inputs_raise_value_error(self) -> None:
        with self.assertRaises(ValueError):
            compute_swap_xva(SwapXVASpec(notional=-1.0))
        with self.assertRaises(ValueError):
            compute_swap_xva(SwapXVASpec(recovery=1.0))

    def test_warm_svg_html_report_generation(self) -> None:
        res = compute_swap_xva(SwapXVASpec(), n_paths=300, seed=5)
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "xva.html"
            doc = generate_html_report(res, output_path=out)
            self.assertTrue(out.exists())
            self.assertIn("<svg", doc)
            self.assertIn("Counterparty Credit Risk", doc)

    def test_lm_studio_xva_memo_live_mock(self) -> None:
        res = compute_swap_xva(SwapXVASpec(), n_paths=200, seed=7)
        fake = MagicMock()
        fake.__enter__.return_value = fake
        fake.read.return_value = json.dumps(
            {"model": "qwen2.5-14b-instruct", "choices": [{"message": {"content": "Require daily CSA collateral to cut PFE."}}]}
        ).encode("utf-8")
        with patch("urllib.request.urlopen", return_value=fake):
            memo = generate_xva_desk_memo(res)
        self.assertEqual(memo.source, "lm_studio")
        self.assertIn("CSA collateral", memo.memo)

    def test_lm_studio_xva_memo_offline_fallback(self) -> None:
        res = compute_swap_xva(SwapXVASpec(), n_paths=200, seed=7)
        with patch("urllib.request.urlopen", side_effect=OSError("offline")):
            memo = generate_xva_desk_memo(res, base_url="http://127.0.0.1:9/v1")
        self.assertEqual(memo.source, "offline_fallback")
        self.assertIn("Counterparty Credit Risk", memo.memo)

    def test_cli_with_lm_studio_flag(self) -> None:
        with patch("urllib.request.urlopen", side_effect=OSError("offline")):
            rc = cli_main(["--paths", "150", "--lm-studio"])
        self.assertEqual(rc, 0)


if __name__ == "__main__":
    unittest.main()
