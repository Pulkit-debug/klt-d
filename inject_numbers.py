"""Inject real numbers from results/*.csv into paper/paper.md."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RESULTS = ROOT / "results"
TEMPLATE = Path(__file__).parent / "paper_template.md"
OUTPUT = Path(__file__).parent / "paper.md"


def load(name: str) -> pd.DataFrame:
    return pd.read_csv(RESULTS / name, comment="#")


def fmt_pct(x: float) -> str:
    return f"{100 * x:.2f}%"


def fmt_ci(row: pd.Series, prefix: str) -> str:
  mean = row[f"{prefix}_mean"] if f"{prefix}_mean" in row else row.get(f"{prefix}", row.get("D_mean"))
  lo = row.get(f"{prefix}_ci_lower", row.get("D_ci_lower", mean))
  hi = row.get(f"{prefix}_ci_upper", row.get("D_ci_upper", mean))
  return f"{fmt_pct(mean)} [{fmt_pct(lo)}, {fmt_pct(hi)}]"


def main() -> None:
    e1 = load("e1_firstpassage_validation.csv")
    e3s = load("e3_sigma_star_summary.csv")
    e5 = load("e5_archetype_tournament.csv")
    e6 = load("e6_luck_vs_rs.csv")
    traj = load("tournament_trajectory.csv")

    max_err = e1["abs_error"].max()
    mean_err = e1["abs_error"].mean()

    vpl = e5[e5["strategy"] == "VariancePenalizedLatch"].iloc[0]
    gambler = e5[e5["strategy"] == "GreedyGambler"].iloc[0]
    grinder = e5[e5["strategy"] == "PureGrinder"].iloc[0]
    ucb = e5[e5["strategy"] == "UCB_Explorer"].iloc[0]

    # E5: honest winner (highest arrival) and VPL's rank — do NOT assume VPL wins.
    e5_sorted = e5.sort_values("arrival_mean", ascending=False).reset_index(drop=True)
    winner = e5_sorted.iloc[0]
    vpl_rank = int(e5_sorted.index[e5_sorted["strategy"] == "VariancePenalizedLatch"][0]) + 1

    # Full E5 table (all archetypes, sorted by arrival), built from the CSV.
    def _row(r: pd.Series) -> str:
        return (f"| {r['strategy']} | {fmt_ci(r, 'arrival')} | "
                f"{fmt_ci(r, 'ruin')} | {fmt_ci(r, 'burnout')} | "
                f"{'' if pd.isna(r['median_steps']) else int(r['median_steps'])} |")
    e5_table = "\n".join(_row(r) for _, r in e5_sorted.iterrows())

    # E6: does variance-penalization actually FILTER RS but not Luck? Compare the
    # arrival drag (D at lowest noise minus D at highest noise) for VPL vs GreedyGambler.
    def drag(strategy: str, axis: str) -> float:
        sub = e6[e6["strategy"] == strategy]
        eff = sub.groupby(axis)["D_mean"].mean()
        return float(eff.iloc[0] - eff.iloc[-1]) if len(eff) > 1 else 0.0

    rs_drag_vpl = drag("VariancePenalizedLatch", "sigma_RS")
    rs_drag_gam = drag("GreedyGambler", "sigma_RS")
    luck_drag_vpl = drag("VariancePenalizedLatch", "sigma_luck")
    luck_drag_gam = drag("GreedyGambler", "sigma_luck")

    final_gen = traj.iloc[-1]
    share_cols = [c for c in traj.columns if c not in ("generation", "dominant")]
    dominant = max(share_cols, key=lambda c: final_gen[c])

    numbers = {
        "E1_MAX_ERROR": f"{max_err:.4f}",
        "E1_MEAN_ERROR": f"{mean_err:.4f}",
        "E1_N_PAIRS": str(len(e1)),
        "SIGMA_STAR_THEORY": f"{e3s['sigma_star_theory'].iloc[0]:.3f}",
        "SIGMA_STAR_EMPIRICAL": f"{e3s['sigma_star_empirical'].iloc[0]:.3f}",
        "E5_TABLE": e5_table,
        "E5_WINNER": str(winner["strategy"]),
        "E5_WINNER_ARRIVAL": fmt_ci(winner, "arrival"),
        "VPL_RANK": str(vpl_rank),
        "VPL_ARRIVAL": fmt_ci(vpl, "arrival"),
        "VPL_RUIN": fmt_ci(vpl, "ruin"),
        "GAMBLER_ARRIVAL": fmt_ci(gambler, "arrival"),
        "GAMBLER_RUIN": fmt_ci(gambler, "ruin"),
        "GRINDER_ARRIVAL": fmt_ci(grinder, "arrival"),
        "UCB_ARRIVAL": fmt_ci(ucb, "arrival"),
        "RS_DRAG_VPL": fmt_pct(rs_drag_vpl),
        "RS_DRAG_GAMBLER": fmt_pct(rs_drag_gam),
        "LUCK_DRAG_VPL": fmt_pct(luck_drag_vpl),
        "LUCK_DRAG_GAMBLER": fmt_pct(luck_drag_gam),
        "TOURNAMENT_DOMINANT": str(dominant),
        "TOURNAMENT_DOMINANT_SHARE": f"{100 * final_gen[dominant]:.1f}%",
        "TOURNAMENT_FINAL_VPL_SHARE": f"{100 * final_gen.get('VariancePenalizedLatch', 0):.1f}%",
    }

    if TEMPLATE.exists():
        text = TEMPLATE.read_text()
    else:
        text = _default_template()

    for key, val in numbers.items():
        text = text.replace(f"{{{{{key}}}}}", val)

    OUTPUT.write_text(text)
    print(f"Wrote {OUTPUT} with {len(numbers)} injected values")


def _default_template() -> str:
    return (Path(__file__).parent / "paper_template.md").read_text()


if __name__ == "__main__":
    main()
