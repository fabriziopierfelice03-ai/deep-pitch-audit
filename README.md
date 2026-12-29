<div align="center">

# DeepPitch v3.2 — Public Audit Ledger & Research Showcase

### Cryptographically Verified Live Track Record (`SHA-256 Commit-Reveal`) · 5-Layer Probabilistic Football Pricing · `C++20` In-Play Execution (`Live Sentinel`)

[![Live Verified Dashboard](https://img.shields.io/badge/Live%20Dashboard-deep--pitch.duckdns.org-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)](https://deep-pitch.duckdns.org)
[![Audit Protocol](https://img.shields.io/badge/Audit%20Protocol-SHA--256%20Commit--Reveal-2ea043?style=for-the-badge)](#cryptographic-commit-reveal-audit-protocol)
[![Zero Live Sharp Feed](https://img.shields.io/badge/Live%20Sharp%20Feed-None%20(%E2%82%AC0%20API)-00599C?style=for-the-badge)](#walk-forward-research-benchmarks)

**[Open Live Tracking & Crypto-Audit Dashboard (`https://deep-pitch.duckdns.org`) →](https://deep-pitch.duckdns.org)**

</div>

---

## Overview

This repository is the **public cryptographic audit ledger and research showcase** for **DeepPitch** (pre-match probabilistic pricing & execution across Europe's Top-5 football leagues: `E0`, `I1`, `SP1`, `D1`, `F1`) and **Live Sentinel** (`C++20` low-latency in-play pricing & hedging engine).

To protect intellectual property and retail liquidity while preserving **100% mathematical accountability** on live results:
- The core pricing engine (`deep-pitch`) and in-play `C++20` execution engine (`live-sentinel`) are maintained in **private repositories**.
- Every live selection (both `MAIN` production bets across `1X2 / O/U 2.5 / AH` and `SHADOW` multi-market expansion across `O/U 3.5 / BTTS / DNB`) is **cryptographically committed before kickoff** into this public repository via salted `SHA-256` and **automatically revealed post-match** with realized Closing Line Value (`CLV`) and P&L.
- On the **[Live Dashboard (`https://deep-pitch.duckdns.org`)](https://deep-pitch.duckdns.org)**, all settled history, bankroll curves, CLV breakdowns, and `SHA-256` audit status are publicly visible; active pre-kickoff positions are displayed strictly as zero-knowledge `SHA-256` commitments until full-time.

---

## Cryptographic Commit-Reveal Audit Protocol

To make retroactive editing, cherry-picking, or omission of losing bets **mathematically impossible** without leaking pre-kickoff picks:

1. **Pre-Kickoff Commitment (`commits_2026_2027.jsonl`):**
   Before kickoff (`10:00 CET` Track 1 and `T-45m` Track 2), the scanner generates a 128-bit cryptographic salt, serializes the full bet payload in canonical JSON (`sort_keys=True`), computes its `SHA-256` digest, and pushes **only the zero-knowledge commitment** (`commit_id`, `commit_ts_utc`, `ledger`, `track`, `match_date`, `league`, `sha256`) to this public repository.
2. **Post-Match Reveal (`reveals_2026_2027.csv`):**
   After full-time settlement and official closing-odds ingestion, the settlement engine publishes the complete bet details, `salt`, canonical payload, final result, P&L, and realized `CLV` (`IT Retail` & `Sharp Reference`).
3. **1-Command Independent Verification (Zero Dependencies):**
   Anyone can clone this repository and verify bit-for-bit hash integrity and `100%` reveal coverage:
   ```bash
   python verify_ledger.py
   ```
4. **2026 Pre-Privatization Genesis Block (`genesis_2026_snapshot.json`):**
   All `142` live 2026/27 bets placed prior to `2026-12-29` (while `deep-pitch` was public on GitHub) are immutably frozen in [`archive_2026_settled.csv`](archive_2026_settled.csv) and [`archive_v3_benchmark_2026_settled.csv`](archive_v3_benchmark_2026_settled.csv) with `SHA-256` checksums verified by `verify_ledger.py`:
   - **2026 Settled Main Ledger (`Aug–Dec 2026`):** `142` bets (`67W / 75L`), **`+€122.88` PnL**, **`+4.98%` ROI**, ending bankroll **`€1,122.38`** (from `€1,000.00`).
   - **2026 v3.1 Benchmark Audit (`Dec 2026`, pre-v3.2 upgrade):** `31` bets, `-0.01%` Avg CLV (IT), `-1.67%` Avg CLV (Sharp), `-€22.55` PnL.
   - **2027+ Live Era (`v3.2` Dual-Track + Multi-Market Shadow):** 100% tracked via salted `SHA-256` Commit-Reveal in [`commits_2026_2027.jsonl`](commits_2026_2027.jsonl) → [`reveals_2026_2027.csv`](reveals_2026_2027.csv).

---

## High-Level System Architecture (`DeepPitch v3.2` + `Live Sentinel`)

1. **Layer 1 — Causal State-Space Team Strength:** Adaptive Kalman filter with dynamic league/stadium home-field advantage and promoted-team uncertainty resets (fed strictly on historical data $t' < t$).
2. **Layer 2 — Player-Level Priors, Non-Shot Threat & Lineup Chemistry:** Strictly causal Empirical Bayes goalkeeper & outfield player priors, non-shot progression threat, lineup continuity, and 55-pair starter co-appearance chemistry.
3. **Layer 3 — Non-Stationary Markov Scoreline Matrix (`Marco 9×9`):** Joint scoreline evolution generating full consistent probabilities across `1X2`, Totals (`O/U`), Asian Handicaps, `BTTS`, and `DNB` directly from one coherent generative process.
4. **Layer 4 — Context Calibration:** Grouped-Ridge schedule/motivation adjustments on `1X2` with direct `9×9` exact pricing on `O/U 2.5` and quarter/half/integer `AH`.
5. **Layer 5 — 3-Tier Regime-Aware Meta-Labeling (`Official` / `Predicted EIV` / `No-XI Floor`):** Adverse-selection filter with zero live sharp-bookmaker inputs, pure retail market microstructure, conformal lower confidence bounds, and Dual-Track execution (`10:00 CET` + `T-45m` official-lineup sniper).
6. **In-Play Execution (`Live Sentinel` C++20):** Native `C++20` daemon (`7.0 µs` per `9×9` evaluation, zero heap allocations) coupling real-time red-card/live-`npxG` Bayesian updates (`Marco LIVE M5`) with CRRA Bellman backward induction and a 74-column real-time market microstructure + competing-risks hazard + Opta telemetry recorder for offline RL research.

---

## Walk-Forward Research Benchmarks

### 1. Strictly-Causal Out-of-Sample Probabilistic Accuracy (`1X2` Brier Score, `8` Seasons)

| Model / Benchmark | OOF `2019–2024` (`n=7,874`) | Walk-Forward `2024/25` (`n=1,553`) | Walk-Forward `2025/26` (`n=1,641`) | `2025/26` Core `MD 6–29` (`n=1,149`) | **Virgin `2026/27 YTD`** (`n=596`) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **DeepPitch `v1`** *(Legacy MLP)* | `0.59410` | `0.58463` | `0.59850` | — | — |
| **DeepPitch `v2.2`** *(5-Head ML Ensemble)* | `0.58580` | `0.57279` | `0.58720` | — | — |
| **DeepPitch `v3.2`** *(5-Layer Probabilistic)* | **`0.58197`** | **`0.56954`** | **`0.57977`** | **`0.57574`** | **`0.56409`** |
| **Sharp Closing Line** *(Pinnacle / BFE Close)* | `0.57722` | `0.56683` | `0.58113` | `0.57877` | `0.56380` |

* Across `11,775` Top-5 matches (`2019–2026/27 YTD`), `v3.2` achieves **`ECE = 0.48%`** on `1X2` and **`ECE = 1.16%`** on `Over 2.5`, finishing `-1.36 bps` ahead of Sharp Close in `2025/26` and within `+0.29 bps` on the untouched `2026/27 YTD` forward split.

<p align="center">
  <img src="charts/v32_01_brier_benchmark.png" alt="DeepPitch v3.2 Multi-Season Brier Benchmark" width="96%" />
</p>

<p align="center">
  <img src="charts/v32_02_calibration_deciles.png" alt="DeepPitch v3.2 Calibration Deciles (1X2 & Over 2.5)" width="96%" />
</p>

---

### 2. 7-Season Strictly-Causal Walk-Forward Portfolio (`2020/21 → 2026/27 YTD`, Match-Clustered SEs)

All 5 layers refitted strictly expanding-window (`< S`), day-end compounding from `€1,000`, Liang–Zeger match-clustered `t`-statistics, and zero live sharp-bookmaker inputs:

| Strategy (Zero Live Sharp Feed, `€1,000` Start) | 6Y Bets | 6Y CLV (`t_clust`) | 6Y Wtd ROI | 6Y MaxDD | 6Y Sharpe | 6Y `€1k →` | 2Y (`24–26`) `CLV / DD / Sh` | **Virgin `2026/27 YTD`** `n / CLV / Ret%` | **Full 7Y `€1k →`** |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`v3.1` Legacy Baseline** | `2,109` | `+2.11%` (`+12.95`) | `+6.37%` | `31.3%` | `1.20` | `€3,778` | `+2.24% / 12.0% / 2.31` | `136 / +1.71% / -5.4%` | `€3,572` |
| **`v3.2` No-XI Safe Floor** | `1,824` | `+2.04%` (`+11.76`) | `+7.75%` | **`22.4%`** | `1.35` | `€3,621` | `+1.98% / 6.5% / 3.02` | `123 / +2.31% / -2.1%` | `€3,546` |
| **`v3.2` Morning `10:00` Only (`EIV`)** | `1,975` | `+2.15%` (`+13.14`) | `+6.58%` | `24.6%` | `1.12` | `€3,182` | `+2.40% / 6.1% / 2.57` | `124 / +2.15% / +3.9%` | `€3,306` |
| **`v3.2` Dual-Track PROD (Hard `T=0` Stress)** | `2,764` | `+1.02%` (`+7.98`) | `+3.78%` | `24.2%` | `0.89` | `€2,844` | `+1.00% / 9.6% / 1.56` | `171 / +0.99% / +17.6%` | `€3,346` |
| **`v3.2` Dual-Track PROD (Midpoint `T-45m`, Deployed)** | **`2,481`** | `+1.28%` (`+8.96`) | `+6.20%` | **`22.4%`** | `1.34` | **`€4,542`** | `+1.40% / 9.3% / 2.30` | **`153 / +1.39% / +11.6%`** | **`€5,067`** |
| **`v3.2` Dual-Track PROD (Open ADM)** | `2,207` | `+2.06%` (`+13.00`) | `+7.51%` | `24.9%` | **`1.39`** | `€4,392` | **`+2.41% / 6.4% / 2.99`** | `140 / +2.02% / +4.2%` | `€4,574` |
| **`v3.2` `T-45m` Official @ Open ADM** | `2,190` | **`+2.19%` (`+13.51`)** | **`+7.71%`** | `26.0%` | `1.38` | **`€4,926`** | `+2.50% / 8.4% / 2.69` | `139 / +2.09% / +6.5%` | **`€5,244`** |

<p align="center">
  <img src="charts/v32_03_walkforward_backtest.png" alt="DeepPitch v3.2 7-Season Walk-Forward Portfolio Audit" width="96%" />
</p>

<p align="center">
  <img src="charts/v32_04_predicted_xi_eiv_stress.png" alt="DeepPitch v3.2 Predicted-XI Errors-in-Variables Stress Test" width="96%" />
</p>

---

### 3. In-Play World Model Accuracy (`Marco LIVE M5`, `57,955` Live Opta Snapshots)

<p align="center">
  <img src="charts/v32_05_marco_live_m5.png" alt="DeepPitch v3.2 Marco LIVE M5 In-Play Accuracy" width="96%" />
</p>

---

## Known Risks & Methodology Notes

1. **Late-Window Odds Slippage (`T-45m`):** At `T-45m`, sharp markets have already priced official lineups; a stricter late-window threshold mitigates closing-vig drag, evaluated under both Midpoint and Hard `T=0` closing stress.
2. **Multiple-Testing Discipline:** While `2026/27 YTD` (`Aug–Nov 2026`, `596` matches) was never touched during `v3.2` research, ongoing live performance is judged strictly on out-of-sample **Net Realized CLV** logged via the cryptographic Commit-Reveal protocol above.
3. **Retail Liquidity & Account Limits:** Consistent positive-CLV execution on soft retail books faces staking-limit risk; the live audit ledger tracks both retail execution and sharp institutional reference closing lines independently.

---

## Repository Contents

```text
deep-pitch-audit/
├── verify_ledger.py                         # Zero-dependency independent SHA-256 Commit-Reveal auditor
├── commits_2026_2027.jsonl                  # Append-only pre-kickoff zero-knowledge SHA-256 commitments
├── reveals_2026_2027.csv                    # Post-match full reveals (salt, payload, result, PnL, Closing CLV)
├── audit_summary.json                       # Machine-readable live integrity counters
├── genesis_2026_snapshot.json               # Pre-privatization 2026 Genesis Block checksums & KPIs
├── archive_2026_settled.csv                 # Frozen 2026 settled ledger (142 bets, Aug-Dec 2026)
├── archive_v3_benchmark_2026_settled.csv    # Frozen Dec 2026 v3 benchmark ledger (31 bets)
└── charts/                                  # Official DeepPitch v3.2 evaluation figures
```

---

## Inquiries & Intellectual Property

The public verification script (`verify_ledger.py`) and audit artifacts in this repository are published strictly for transparent live-track-record auditing and research review. The underlying pricing models (`DeepPitch`), live execution engine (`Live Sentinel C++20`), and proprietary telemetry datasets are closed-source and © 2026 Fabrizio Pierfelice (All Rights Reserved).
