#!/usr/bin/env python3
import argparse
import csv
import pathlib

DATA = pathlib.Path(__file__).parent / "dataset" / "voice-agent-pricing-2027.csv"

def estimate_monthly(row: dict, minutes: int, seats: int, hipaa: bool) -> tuple[float, float]:
    base = float(row["base_monthly_usd"])
    inc = int(row["included_minutes"])
    over = max(0, minutes - inc)
    low_rate = float(row["effective_per_min_low_usd"])
    high_rate = float(row["effective_per_min_high_usd"])
    seat_cost = 0.0 if row["bundled_phone_and_inbox"] == "true" else seats * float(row["external_seat_cost_usd"])
    hipaa_cost = float(row["hipaa_addon_monthly_usd"]) if hipaa else 0.0
    return (base + over * low_rate + seat_cost + hipaa_cost, base + over * high_rate + seat_cost + hipaa_cost)

def main() -> None:
    ap = argparse.ArgumentParser(description="2027 AI Voice Agent All-In TCO Calculator")
    ap.add_argument("--minutes", type=int, default=10000)
    ap.add_argument("--seats", type=int, default=10)
    ap.add_argument("--hipaa", action="store_true")
    args = ap.parse_args()

    with DATA.open(newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))

    print(f"Scenario: {args.minutes:,} monthly minutes | {args.seats} teammates | HIPAA={'Yes' if args.hipaa else 'No'}\n")
    print(f"{'Platform':32s} {'Monthly Low':>14s} {'Monthly High':>14s} {'Annual Low':>14s}")
    print("-" * 78)
    scored = [(r["platform"], *estimate_monthly(r, args.minutes, args.seats, args.hipaa)) for r in rows]
    for name, lo, hi in sorted(scored, key=lambda x: x[1]):
        print(f"{name:32s} ${lo:13,.2f} ${hi:13,.2f} ${lo * 12:13,.2f}")

if __name__ == "__main__":
    main()
