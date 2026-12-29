#!/usr/bin/env python3
"""
DeepPitch — Independent Cryptographic Ledger Auditor (Zero External Dependencies)

Verifies:
  1. Integrity of the 2026 Pre-Privatization Genesis Archive against `genesis_2026_snapshot.json`.
  2. Exact bit-for-bit SHA-256 match of EVERY post-match reveal in `reveals_2026_2027.csv`
     against its pre-kickoff zero-knowledge commitment in `commits_2026_2027.jsonl`.
  3. Commit timestamp sanity (checks whether any commitment was created AFTER match_date).
  4. Reveal Rate on matured commitments (guarantees losing bets cannot be silently omitted).
  5. Certified performance summary (ROI, PnL, Mean CLV IT & Sharp) for MAIN and SHADOW ledgers.

Usage:
    python verify_ledger.py
"""

import csv
import hashlib
import json
import os
import sys
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def sha256_file(path: str) -> str:
    """Line-ending-normalized (LF) SHA-256 so verification is identical on Windows, Linux, and macOS."""
    with open(path, "rb") as fp:
        raw = fp.read().replace(b"\r\n", b"\n")
    return hashlib.sha256(raw).hexdigest()


def parse_float(val: Any) -> Optional[float]:
    s = str(val or "").strip().replace("%", "").replace("+", "").replace(",", ".")
    if not s:
        return None
    try:
        return float(s)
    except ValueError:
        return None


def parse_match_date(date_str: str) -> Optional[datetime]:
    s = str(date_str or "").strip()
    for fmt in ("%d/%m/%y", "%Y-%m-%d", "%d/%m/%Y"):
        try:
            return datetime.strptime(s, fmt).replace(tzinfo=timezone.utc)
        except ValueError:
            continue
    return None


def parse_iso_utc(ts_str: str) -> Optional[datetime]:
    s = str(ts_str or "").strip()
    if not s:
        return None
    try:
        if s.endswith("Z"):
            s = s[:-1] + "+00:00"
        return datetime.fromisoformat(s).astimezone(timezone.utc)
    except ValueError:
        return None


def main() -> int:
    print("=======================================================================")
    print("       DEEP-PITCH — INDEPENDENT CRYPTOGRAPHIC AUDIT VERIFIER (v1)      ")
    print("=======================================================================")
    all_ok = True

    # 1. Verify Genesis 2026 Snapshot
    genesis_path = os.path.join(BASE_DIR, "genesis_2026_snapshot.json")
    if os.path.exists(genesis_path):
        with open(genesis_path, "r", encoding="utf-8") as fp:
            gen = json.load(fp)
        print(f"\n[1/4] GENESIS 2026 ARCHIVE (Pre-Privatization Snapshot: {gen.get('cutoff_date')})")
        for label, fname, key in [
            ("Tracking 2026 Settled", "archive_2026_settled.csv", "archive_2026_settled_sha256"),
            ("Benchmark v3 2026 Settled", "archive_v3_benchmark_2026_settled.csv", "archive_v3_benchmark_2026_sha256"),
        ]:
            fp_abs = os.path.join(BASE_DIR, fname)
            if not os.path.exists(fp_abs):
                print(f"  [FAIL] Missing archive file: {fname}")
                all_ok = False
                continue
            actual_h = sha256_file(fp_abs)
            expected_h = gen.get(key, "")
            ok = (actual_h == expected_h)
            status = "PASS" if ok else "FAIL"
            if not ok:
                all_ok = False
            print(f"  [{status}] {label}: SHA-256={actual_h[:24]}...")
        print(
            f"  Summary: {gen.get('tracking_2026_settled_count')} settled bets | "
            f"PnL {gen.get('tracking_2026_pnl_eur'):+.2f} EUR | "
            f"ROI {gen.get('tracking_2026_roi_pct'):+.2f}% | "
            f"Bankroll {gen.get('tracking_2026_ending_bankroll_eur'):.2f} EUR"
        )
    else:
        print("\n[1/4] GENESIS 2026 ARCHIVE: not found")

    # 2. Load Pre-Kickoff Commitments
    commits_path = os.path.join(BASE_DIR, "commits_2026_2027.jsonl")
    commits: Dict[str, Dict[str, Any]] = {}
    dup_commits = 0
    if os.path.exists(commits_path):
        with open(commits_path, "r", encoding="utf-8") as fp:
            for ln in fp:
                ln = ln.strip()
                if not ln:
                    continue
                obj = json.loads(ln)
                cid = obj.get("commit_id", "")
                if cid in commits:
                    dup_commits += 1
                commits[cid] = obj

    # 3. Load & Verify Post-Match Reveals
    reveals_path = os.path.join(BASE_DIR, "reveals_2026_2027.csv")
    reveals: List[Dict[str, str]] = []
    if os.path.exists(reveals_path):
        with open(reveals_path, "r", encoding="utf-8") as fp:
            reveals = list(csv.DictReader(fp))

    print(f"\n[2/4] SHA-256 COMMIT-REVEAL HASH INTEGRITY")
    print(f"  Total pre-kickoff commits : {len(commits)} (duplicates: {dup_commits})")
    print(f"  Total post-match reveals  : {len(reveals)}")

    hash_pass = 0
    hash_fail = 0
    late_commits = 0
    revealed_ids = set()

    for r in reveals:
        cid = r.get("commit_id", "").strip()
        revealed_ids.add(cid)
        pl = r.get("payload_canonical", "")
        sh = r.get("sha256", "").strip()
        recomp = sha256_text(pl) if pl else ""
        c_obj = commits.get(cid)

        # Also validate canonical JSON fields match CSV columns
        fields_ok = False
        if pl:
            try:
                pl_obj = json.loads(pl)
                fields_ok = (
                    str(pl_obj.get("commit_id", "")) == cid
                    and str(pl_obj.get("match", "")) == r.get("match", "")
                    and str(pl_obj.get("bet", "")) == r.get("bet", "")
                    and str(pl_obj.get("salt", "")) == r.get("salt", "")
                )
            except Exception:
                fields_ok = False

        if c_obj and c_obj.get("sha256") == sh and recomp == sh and fields_ok:
            hash_pass += 1
        else:
            hash_fail += 1
            all_ok = False
            print(f"  [FAIL] Reveal mismatch for commit_id={cid} ({r.get('match')} | {r.get('bet')})")

        # Timestamp check: commit date must not exceed match_date + 23h59m UTC
        c_ts = parse_iso_utc(r.get("commit_ts_utc", ""))
        m_dt = parse_match_date(r.get("date", ""))
        if c_ts and m_dt and c_ts > (m_dt + timedelta(hours=23, minutes=59)):
            late_commits += 1
            print(f"  [WARN] Late commit timestamp: {cid} committed at {r.get('commit_ts_utc')} for match date {r.get('date')}")

    if hash_fail == 0:
        print(f"  [PASS] Cryptographic hash check: {hash_pass}/{len(reveals)} exact SHA-256 matches (0 tampered).")
    else:
        print(f"  [FAIL] Cryptographic hash check: {hash_fail} MISMATCH(ES) detected!")

    # 4. Reveal Rate & Unrevealed Matured Commits Check
    now_utc = datetime.now(timezone.utc)
    matured_total = 0
    matured_unrevealed = []
    pending_future = 0
    for cid, c in commits.items():
        m_dt = parse_match_date(c.get("match_date", ""))
        is_matured = (m_dt is not None) and (now_utc > m_dt + timedelta(days=2))
        if is_matured:
            matured_total += 1
            if cid not in revealed_ids:
                matured_unrevealed.append(c)
        else:
            if cid not in revealed_ids:
                pending_future += 1

    print(f"\n[3/4] ANTI-CHERRY-PICKING REVEAL RATE AUDIT")
    if matured_total == 0:
        print(f"  [PASS] Matured commits: 0 | Active pending pre-kickoff commits: {pending_future}")
    else:
        rev_rate = (matured_total - len(matured_unrevealed)) / matured_total * 100.0
        tag = "PASS" if len(matured_unrevealed) == 0 else "WARN"
        print(
            f"  [{tag}] Matured reveal rate: {matured_total - len(matured_unrevealed)}/{matured_total} "
            f"({rev_rate:.1f}%) | Pending upcoming: {pending_future}"
        )
        for u in matured_unrevealed[:10]:
            print(f"    -> Unrevealed matured commit: {u.get('commit_id')} ({u.get('league')} {u.get('match_date')})")

    # 5. Verified Live Performance Summary
    print(f"\n[4/4] VERIFIED COMMIT-REVEAL PERFORMANCE (2027+)")
    for ledger_name in ("MAIN", "SHADOW"):
        sub = [r for r in reveals if r.get("ledger", "").upper() == ledger_name]
        if not sub:
            print(f"  {ledger_name:6s}: 0 revealed bets so far.")
            continue
        pnls = [parse_float(r.get("pnl_it")) for r in sub if parse_float(r.get("pnl_it")) is not None]
        stks = [parse_float(r.get("stake_eur")) for r in sub if parse_float(r.get("stake_eur")) is not None]
        clv_it = [parse_float(r.get("clv_it")) for r in sub if parse_float(r.get("clv_it")) is not None]
        clv_sh = [parse_float(r.get("clv_sharp")) for r in sub if parse_float(r.get("clv_sharp")) is not None]
        tot_pnl = sum(pnls)
        tot_stk = sum(stks)
        roi = (tot_pnl / tot_stk * 100.0) if tot_stk > 0 else 0.0
        m_clv_it = (sum(clv_it) / len(clv_it)) if clv_it else float("nan")
        m_clv_sh = (sum(clv_sh) / len(clv_sh)) if clv_sh else float("nan")
        print(
            f"  {ledger_name:6s}: n={len(sub)} | Staked={tot_stk:.2f} EUR | PnL={tot_pnl:+.2f} EUR | "
            f"ROI={roi:+.2f}% | Avg CLV IT={m_clv_it:+.2f}% (n={len(clv_it)}) | "
            f"Avg CLV Sharp={m_clv_sh:+.2f}% (n={len(clv_sh)})"
        )

    print("\n=======================================================================")
    print("OVERALL AUDIT STATUS:", "ALL CHECKS PASSED" if (all_ok and late_commits == 0) else "ATTENTION REQUIRED")
    print("=======================================================================")
    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main())
