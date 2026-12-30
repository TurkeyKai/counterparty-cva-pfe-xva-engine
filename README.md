# Counterparty Credit Risk: EPE, 95% PFE, CVA & DVA Engine (`counterparty-cva-pfe-xva-engine`)

> **Beginner-Friendly Bilingual Guide (English Primary + 中文详解)**  
> A **zero-dependency pure-Python** OTC derivatives counterparty credit risk engine simulating Vasicek/Hull-White short-rate paths to compute **Expected Exposure (EE)**, **Expected Positive Exposure (EPE)**, **95% Potential Future Exposure (PFE)**, unilateral **CVA**, and bilateral **DVA** with the classic hump-shaped swap exposure profile.  
> 零依赖纯 Python 场外衍生品交易对手信用风险（XVA）引擎：蒙特卡洛模拟利率互换全生命周期敞口，计算 **EE、EPE、95% PFE、单边 CVA 与双边 DVA**，并绘制经典的驼峰型敞口曲线。

---

## Step-by-Step Quickstart | 零基础分步运行指南

```bash
git clone https://github.com/TurkeyKai/counterparty-cva-pfe-xva-engine.git
cd counterparty-cva-pfe-xva-engine
PYTHONPATH=src python3 -m unittest discover -s tests -v
PYTHONPATH=src python3 -m xva_engine --lm-studio --report docs/sample_xva_report.html
open docs/sample_xva_report.html
```

---

## Step-by-Step Beginner Walkthrough (EN + 中文详解)

1. **Step 1 — Simulate Swap MTM Paths (`compute_swap_xva`) (模拟利率互换全周期估值路径)**  
   Under Vasicek/Hull-White short-rate dynamics, positive exposure $\max(V_t, 0)$ initially expands due to rate diffusion and later decays to zero as remaining swap payments amortize—forming the signature **hump-shaped exposure curve**.
2. **Step 2 — Measure EPE & 95% PFE (计算期望正敞口 EPE 与 95% 潜在未来敞口 PFE)**  
   EPE captures average credit exposure over the swap's life, while 95% PFE measures tail exposure used by bank credit officers to set counterparty credit limits.
3. **Step 3 — Compute Unilateral CVA & Bilateral DVA (计算单边 CVA 与双边 DVA)**  
   Integrate $\text{LGD} \times DF(t) \times \text{EE}(t) \times \Delta PD(t)$ across the counterparty's survival curve for CVA, and subtract your own default-risk adjustment (DVA) for Bilateral CVA.
4. **Step 4 — Local LM Studio Credit & CSA Mitigation Brief (`--lm-studio`) (本地 LM Studio XVA 风控简报)**  
   Pass `--lm-studio` to query your local LM Studio server (`http://localhost:1234/v1/chat/completions`) for a concise CSA/clearing mitigation memo, with automatic offline deterministic fallback.

---

## Author | 作者

**Kai Teng (滕凯)** — Honours B.Sc. Specialist in Actuarial Science, University of Toronto · SOA Affiliate Member · [Portfolio](https://turkeykai.github.io)
