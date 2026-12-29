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
PYTHONPATH=src python3 -m xva_engine --report docs/sample_xva_report.html
open docs/sample_xva_report.html
```

---

## Author | 作者

**Kai Teng (滕凯)** — Honours B.Sc. Specialist in Actuarial Science, University of Toronto · SOA Affiliate Member · [Portfolio](https://turkeykai.github.io)
