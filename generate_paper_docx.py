#!/usr/bin/env python3
"""Generate a full research-paper DOCX from results/*.csv and figures/*.png."""

from __future__ import annotations

from datetime import date
from pathlib import Path

import pandas as pd
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.shared import Inches, Pt, RGBColor

ROOT = Path(__file__).resolve().parent.parent
RESULTS = ROOT / "results"
FIGURES = ROOT / "figures"
OUTPUT = Path(__file__).resolve().parent / "KLT-D_Research_Paper.docx"


def load(name: str) -> pd.DataFrame:
    return pd.read_csv(RESULTS / name, comment="#")


def fmt_pct(x: float) -> str:
    return f"{100 * x:.2f}%"


def fmt_ci(row: pd.Series, prefix: str) -> str:
    mean = row[f"{prefix}_mean"]
    lo = row[f"{prefix}_ci_lower"]
    hi = row[f"{prefix}_ci_upper"]
    return f"{fmt_pct(mean)} [{fmt_pct(lo)}, {fmt_pct(hi)}]"


def add_heading(doc: Document, text: str, level: int = 1):
    return doc.add_heading(text, level=level)


def add_para(doc: Document, text: str, bold: bool = False, italic: bool = False):
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.bold = bold
    run.italic = italic
    return p


def add_equation(doc: Document, text: str):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(text)
    run.italic = True
    run.font.size = Pt(11)
    return p


def add_bullet(doc: Document, text: str):
    return doc.add_paragraph(text, style="List Bullet")


def add_figure(doc: Document, stem: str, caption: str, width: float = 5.8):
    path = FIGURES / f"{stem}.png"
    if path.exists():
        doc.add_picture(str(path), width=Inches(width))
        cap = doc.add_paragraph(caption)
        cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        for r in cap.runs:
            r.italic = True
            r.font.size = Pt(9)
    else:
        add_para(doc, f"[Figure missing: {stem}.png]", italic=True)
    doc.add_paragraph()


def add_table(doc: Document, headers: list[str], rows: list[list[str]]):
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    hdr = table.rows[0].cells
    for i, h in enumerate(headers):
        hdr[i].text = h
        for p in hdr[i].paragraphs:
            for r in p.runs:
                r.bold = True
    for row in rows:
        cells = table.add_row().cells
        for i, val in enumerate(row):
            cells[i].text = str(val)
    doc.add_paragraph()
    return table


def collect_numbers() -> dict:
    e1 = load("e1_firstpassage_validation.csv")
    e3s = load("e3_sigma_star_summary.csv")
    e5 = load("e5_archetype_tournament.csv")
    e6 = load("e6_luck_vs_rs.csv")
    traj = load("tournament_trajectory.csv")

    e5_sorted = e5.sort_values("arrival_mean", ascending=False).reset_index(drop=True)
    winner = e5_sorted.iloc[0]
    vpl = e5[e5["strategy"] == "VariancePenalizedLatch"].iloc[0]
    vpl_rank = int(e5_sorted.index[e5_sorted["strategy"] == "VariancePenalizedLatch"][0]) + 1

    def drag(strategy: str, axis: str) -> float:
        sub = e6[e6["strategy"] == strategy]
        eff = sub.groupby(axis)["D_mean"].mean()
        return float(eff.iloc[0] - eff.iloc[-1]) if len(eff) > 1 else 0.0

    final_gen = traj.iloc[-1]
    share_cols = [c for c in traj.columns if c not in ("generation", "dominant")]
    dominant = max(share_cols, key=lambda c: final_gen[c])

    return {
        "e1_max_err": f"{e1['abs_error'].max():.4f}",
        "e1_mean_err": f"{e1['abs_error'].mean():.4f}",
        "e1_n": str(len(e1)),
        "sigma_star_theory": f"{e3s['sigma_star_theory'].iloc[0]:.3f}",
        "sigma_star_emp": f"{e3s['sigma_star_empirical'].iloc[0]:.3f}",
        "e5_sorted": e5_sorted,
        "winner": winner,
        "winner_arrival": fmt_ci(winner, "arrival"),
        "vpl_rank": str(vpl_rank),
        "vpl_arrival": fmt_ci(vpl, "arrival"),
        "vpl_ruin": fmt_ci(vpl, "ruin"),
        "gambler": e5[e5["strategy"] == "GreedyGambler"].iloc[0],
        "gambler_arrival": fmt_ci(e5[e5["strategy"] == "GreedyGambler"].iloc[0], "arrival"),
        "gambler_ruin": fmt_ci(e5[e5["strategy"] == "GreedyGambler"].iloc[0], "ruin"),
        "ucb_arrival": fmt_ci(e5[e5["strategy"] == "UCB_Explorer"].iloc[0], "arrival"),
        "rs_drag_vpl": fmt_pct(drag("VariancePenalizedLatch", "sigma_RS")),
        "rs_drag_gam": fmt_pct(drag("GreedyGambler", "sigma_RS")),
        "luck_drag_vpl": fmt_pct(drag("VariancePenalizedLatch", "sigma_luck")),
        "luck_drag_gam": fmt_pct(drag("GreedyGambler", "sigma_luck")),
        "dominant": dominant,
        "dominant_share": f"{100 * final_gen[dominant]:.1f}%",
        "vpl_share": f"{100 * final_gen.get('VariancePenalizedLatch', 0):.1f}%",
    }


def build_doc() -> Document:
    n = collect_numbers()
    doc = Document()
    style = doc.styles["Normal"]
    style.font.name = "Times New Roman"
    style.font.size = Pt(11)

    # Title
    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    tr = title.add_run(
        "Kinetic Latching Theory — Destination Formulation (KLT-D):\n"
        "A Computational Test of the Latch–Ruin–Exhaustion Theorem"
    )
    tr.bold = True
    tr.font.size = Pt(16)

    sub = doc.add_paragraph()
    sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    sr = sub.add_run(f"Simulation report — generated {date.today().isoformat()}\nAll numbers from results/*.csv")
    sr.italic = True
    sr.font.size = Pt(10)
    doc.add_paragraph()

    # Abstract
    add_heading(doc, "Abstract", 1)
    add_para(
        doc,
        "We present a reproducible computational laboratory for Kinetic Latching Theory — "
        "Destination Formulation (KLT-D), which reframes navigation under multiplicative risk as "
        "maximizing first-passage probability to a goal before ruin or exhaustion, rather than "
        "maximizing expected progress. Two layers of evidence are reported. First, in closed-form-backed "
        "diffusion experiments the Latch–Ruin–Exhaustion (LRE) theorem holds cleanly: Monte Carlo arrival "
        f"matches the analytic first-passage formula (max error {n['e1_max_err']} over {n['e1_n']} parameter pairs), "
        "arrival is exponential in drift-over-variance, floor distance buys survival, and a critical volatility "
        f"Σ* ≈ {n['sigma_star_emp']} renders the goal unreachable. Second, in a blind seven-archetype agent-based "
        f"tournament, the highest arrival is achieved by {n['winner']['strategy']} ({n['winner_arrival']}); "
        f"GreedyGambler is destroyed by ruin ({n['gambler_ruin']}); and Variance-Penalized Latch (VPL) does not "
        f"dominate (arrival {n['vpl_arrival']}, rank {n['vpl_rank']} of 7). E6 explains why: VPL suppresses "
        f"autocorrelated RS drag ({n['rs_drag_vpl']} vs {n['rs_drag_gam']} for GreedyGambler) but cannot filter "
        f"memoryless Luck ({n['luck_drag_vpl']} vs {n['luck_drag_gam']}). Evolutionary dynamics converge toward "
        f"{n['dominant']} ({n['dominant_share']}; VPL share {n['vpl_share']}).",
    )

    # 1 Introduction
    add_heading(doc, "1. Introduction", 1)
    add_para(
        doc,
        "Classical decision models often maximize expected flow — progress per unit time. "
        "KLT-D argues this is the wrong objective for multiplicative, non-ergodic processes with "
        "absorbing ruin: the correct quantity is destination probability D(π) = P(reach goal W before "
        "ruin or burnout within horizon T). Peters (2019) shows that ensemble averages diverge from "
        "time averages under multiplicative dynamics; Kelly (1956) formalizes floor-building as distance "
        "from the ruin wall; Markowitz (1952) supplies the mean–variance control law M = μ − λσ.",
    )
    add_para(
        doc,
        "This paper reports a full simulation test of KLT-D's six-layer architecture and three "
        "closed-form predictions (the LRE theorem), followed by an agent-based tournament of seven "
        "strategy archetypes in a blind K-arm bandit environment with separate RS (autocorrelated, "
        "sense-able) and Luck (memoryless, irreducible) noise channels.",
    )

    # 2 Theory
    add_heading(doc, "2. The KLT-D Framework", 1)
    add_heading(doc, "2.1 Six-Layer Architecture", 2)
    layers = [
        ("Layer 0 — State", "V_t (value), E_t (exhaustion), x_t = ln V_t (log position)"),
        ("Layer 1 — Generators", "HS (deterministic floor), SS (multiplicative jump), RS (autocorrelated volatility), Luck (memoryless shock)"),
        ("Layer 2 — Filters", "DD ∈ (0,1] (dependency), C_t (congestion), h(E) (burnout hazard)"),
        ("Layer 3 — Perception", "S̃_t = W_i · S_t (Wee inside the control loop)"),
        ("Layer 4 — Control", "Variance-Penalized Latch: M = μ̂ − λσ̂; MVT stop rule; ε-exploration"),
        ("Layer 5 — Destination", "D(π) = P(hit goal before ruin and before killing time)"),
    ]
    add_table(doc, ["Layer", "Role"], layers)

    add_heading(doc, "2.2 Sanity Laws", 2)
    add_bullet(doc, "Energy: dE = c_action − r_rest + κ·wear, with κ > 0 (irreversible allostatic load).")
    add_bullet(doc, "Value–energy coupling: no dV > 0 without matching dE > 0.")
    add_bullet(doc, "Exhaustion is a hazard clock, never a divisor.")
    add_bullet(doc, "Hidden_S ∈ [0,1] updated by TD(λ) credit assignment (Sutton 1988).")
    add_bullet(doc, "RS and Luck are separated: RS has memory (sense-able); Luck is i.i.d. (Nagel-irreducible).")

    add_heading(doc, "2.3 Destination Functional", 2)
    add_para(doc, "Work in log-value x_t = ln V_t. Aggregate generators into drift g and volatility Σ:")
    add_equation(doc, "dx_t = g·dt + Σ·dW_t − dK_t")
    add_para(doc, "Barriers: ruin at x = a = ln(V_ruin), goal at x = b = ln(W), start at x₀.")
    add_equation(doc, "D(π) = P[x reaches b before x reaches a, and before killing time τ_kill]")
    add_para(doc, "Ignoring killing, the classic two-barrier first-passage formula is:")
    add_equation(doc, "P(hit b first) = [1 − exp(−2g(x₀−a)/Σ²)] / [1 − exp(−2g(b−a)/Σ²)]   (g ≠ 0)")
    add_para(doc, "For g = 0: P = (x₀ − a) / (b − a).")

    add_heading(doc, "2.4 The LRE Theorem — Three Predictions", 2)
    add_para(doc, "Prediction 1 (Smoothness beats effort):", bold=True)
    add_para(doc, "Arrival is exponential in g/Σ², not linear in effort. Halving Σ can matter more than doubling g.")
    add_para(doc, "Prediction 2 (Floor buys distance):", bold=True)
    add_para(doc, "Survival scales with (x₀ − a), not raw output. Grinding buys distance from the ruin wall.")
    add_para(doc, "Prediction 3 (Critical chaos Σ*):", bold=True)
    add_para(
        doc,
        f"Beyond Σ* ≈ √(2g·min(x₀−a, b−x₀)), the goal becomes unreachable at any effort. "
        f"In our calibration: theory Σ* = {n['sigma_star_theory']}, empirical Σ* = {n['sigma_star_emp']}.",
    )
    add_para(doc, "Survivor condition (KLT-D inequality):", bold=True)
    add_equation(
        doc,
        "W_i·DD·[μ_HS + p_latch·ln(SS·Hidden_S)] > (λ_eff/2)·Σ_RS² + h̄·d(x₀,b) + C_t",
    )

    # 3 Methods
    add_heading(doc, "3. Methods", 1)
    add_heading(doc, "3.1 Simulation Engine", 2)
    add_para(
        doc,
        "All code is in kltd-sim/ (Python 3.12). Parameters live in config.yaml with fixed RNG seed 42. "
        "Closed-form experiments (E1–E4) use dt = 0.01 and run until absorption (up to 500k steps). "
        "Agent-based experiments (E5–E6, tournament) use agent_dt = 1.0 so drift, volatility, energy budget "
        "and goal distance share one commensurate clock. Every reported number is mean ± 95% bootstrap CI "
        "over independent replications; raw CSVs are in results/.",
    )
    add_heading(doc, "3.2 Strategy Archetypes", 2)
    strategies = [
        "PureGrinder — only the grind/floor arm",
        "RecklessInnovator — greedy on highest recent perceived reward",
        "SilverSpoon — high endowment, rarely acts",
        "GreedyGambler — naive latch on V/E spikes (Gambler's Ruin victim)",
        "VariancePenalizedLatch — M = μ̂ − λσ̂ + MVT stop + ε-exploration (KLT-D hero)",
        "ContinuousPavlov — win-stay / lose-shift (Nowak & Sigmund 1993)",
        "UCB_Explorer — UCB1 index (Auer et al. 2002 baseline)",
    ]
    for s in strategies:
        add_bullet(doc, s)

    add_heading(doc, "3.3 Experiments", 2)
    exps = [
        ("E1", "First-passage validation: analytic vs Monte Carlo"),
        ("E2", "Arrival D(g, Σ) surface; double-g vs halve-Σ panel"),
        ("E3", "Critical volatility Σ* sweep at fixed g"),
        ("E4", "Floor distance (x₀ − a) vs arrival"),
        ("E5", "Seven archetypes in full blind environment"),
        ("E6", "RS (filterable) vs Luck (irreducible) for VPL vs GreedyGambler"),
        ("Tournament", "30-generation replicator dynamics; fitness = arrival − 0.5·ruin"),
    ]
    add_table(doc, ["ID", "Description"], exps)

    # 4 Results
    add_heading(doc, "4. Results", 1)

    add_heading(doc, "4.1 E1 — Engine Validation", 2)
    add_para(
        doc,
        f"Across {n['e1_n']} (g, Σ) pairs, maximum |analytic − MC| = {n['e1_max_err']}; "
        f"mean error = {n['e1_mean_err']}. The engine is validated before downstream claims.",
    )
    add_figure(doc, "e1_firstpassage_validation", "Figure 1. E1: Analytic vs Monte Carlo arrival probability.")

    add_heading(doc, "4.2 E2–E4 — LRE Predictions 1–3 (Supported)", 2)
    add_para(doc, "Prediction 1: arrival is exponential in g/Σ² (E2 surface).")
    add_figure(doc, "e2_drift_variance", "Figure 2. E2: Arrival surface D(g, Σ) and double-g vs halve-Σ panel.")
    add_para(
        doc,
        f"Prediction 3: critical Σ* ≈ {n['sigma_star_emp']} (theory {n['sigma_star_theory']}).",
    )
    add_figure(doc, "e3_critical_sigma", "Figure 3. E3: Arrival collapse past critical Σ*.")
    add_para(doc, "Prediction 2: floor distance (x₀ − a) buys arrival exponentially (E4).")
    add_figure(doc, "e4_floor_distance", "Figure 4. E4: Arrival vs floor distance.")

    add_heading(doc, "4.3 E5 — Archetype Tournament (VPL Does Not Dominate)", 2)
    add_para(
        doc,
        f"Highest arrival: {n['winner']['strategy']} ({n['winner_arrival']}). "
        f"VPL ranks {n['vpl_rank']} of 7 (arrival {n['vpl_arrival']}, ruin {n['vpl_ruin']}). "
        f"GreedyGambler ruin rate: {n['gambler_ruin']}. UCB arrival: {n['ucb_arrival']}.",
    )
    rows = []
    for _, r in n["e5_sorted"].iterrows():
        steps = "" if pd.isna(r["median_steps"]) else str(int(r["median_steps"]))
        rows.append([
            r["strategy"],
            fmt_ci(r, "arrival"),
            fmt_ci(r, "ruin"),
            fmt_ci(r, "burnout"),
            steps,
        ])
    add_table(doc, ["Strategy", "Arrival", "Ruin", "Burnout", "Median steps"], rows)
    add_figure(doc, "e5_archetype_tournament", "Figure 5. E5: Archetype tournament outcomes.")

    add_heading(doc, "4.4 E6 — Luck vs RS Filterability", 2)
    add_para(
        doc,
        f"RS drag (D at lowest RS − D at highest RS): VPL {n['rs_drag_vpl']}, "
        f"GreedyGambler {n['rs_drag_gam']}. "
        f"Luck drag: VPL {n['luck_drag_vpl']}, GreedyGambler {n['luck_drag_gam']}. "
        "VPL acts on sense-able RS variance but cannot filter Nagel-irreducible Luck.",
    )
    add_figure(doc, "e6_luck_vs_rs", "Figure 6. E6: RS vs Luck filterability.")

    add_heading(doc, "4.5 Evolutionary Tournament", 2)
    add_para(
        doc,
        f"Replicator dynamics converge toward {n['dominant']} ({n['dominant_share']}). "
        f"Final VPL population share: {n['vpl_share']}.",
    )
    add_figure(doc, "tournament_trajectory", "Figure 7. Population shares over 30 generations.")

    # 5 Discussion
    add_heading(doc, "5. Discussion", 1)
    add_para(
        doc,
        "The results split cleanly. The mathematical core of KLT-D (LRE theorem) is corroborated wherever "
        "tested against closed form (E1–E4): smoothness beats effort, floors buy distance, and Σ* exists. "
        "But the agent-based test refutes the naive corollary that variance-penalized latching must win. "
        "Under an exhaustion clock with an irreducible luck floor, mean-tracking UCB and greedy shortcut-chasing "
        "dominate; GreedyGambler dies to ruin; VPL becomes too conservative and is killed by the clock.",
    )
    add_para(
        doc,
        "This is the paper's central, non-obvious finding. It points to a concrete refinement: a competitive "
        "latch must penalize only sense-able RS variance (net of the estimated luck floor) and must trade "
        "caution against the exhaustion horizon — not minimize total variance unconditionally.",
    )

    # 6 Limitations
    add_heading(doc, "6. Limitations", 1)
    limits = [
        "Fat-tailed shocks may invalidate Σ; closed form is a guide only (Taleb & Douady 2013).",
        "Wee inside the loop creates a POMDP; first-passage formula is a fully-observed idealization.",
        "Non-stationarity: g, Σ, Σ* drift over a lifetime; theorem holds piecewise.",
        "Single scalar goal collapses multi-objective life (health × meaning × money).",
        "Quantitative E5/E6 outcomes depend on agent_dt and filter calibration in config.yaml.",
        "Per Popper (1963): corroboration, not proof, for real human applicability.",
    ]
    for lim in limits:
        add_bullet(doc, lim)

    # 7 Conclusion
    add_heading(doc, "7. Conclusion", 1)
    add_para(
        doc,
        "KLT-D supplies a destination calculus testable by simulation. Its closed-form predictions (E1–E4) hold; "
        "its optimistic behavioural corollary (VPL supremacy) does not survive an honest agent-based test. "
        "Reporting this refutation — and the irreducible moral-luck floor — is what makes the framework "
        "scientifically useful. Reproduce all numbers: python run_all.py in kltd-sim/.",
    )

    # References
    add_heading(doc, "References", 1)
    refs = [
        "Peters, O. (2019). The ergodicity problem in economics. Nature Physics 15, 1216–1221.",
        "Kelly, J. L. (1956). A New Interpretation of Information Rate. Bell System Technical Journal 35, 917–926.",
        "Auer, P., Cesa-Bianchi, N., Fischer, P. (2002). Finite-time Analysis of the Multiarmed Bandit Problem. Machine Learning 47, 235–256.",
        "Markowitz, H. (1952). Portfolio Selection. Journal of Finance 7(1), 77–91.",
        "Robbins, H., Monro, S. (1951). A Stochastic Approximation Method. Annals of Mathematical Statistics 22(3), 400–407.",
        "Simon, H. A. (1955). A Behavioral Model of Rational Choice. Quarterly Journal of Economics 69(1), 99–118.",
        "Nagel, T. (1979). Moral Luck. In Mortal Questions, Cambridge University Press.",
        "Taleb, N. N., Douady, R. (2013). Mathematical definition, mapping, and detection of (anti)fragility. Quantitative Finance 13(11), 1677–1689.",
        "Nagel, T. (1974). What Is It Like to Be a Bat? The Philosophical Review 83(4), 435–450.",
        "Popper, K. (1963). Science: Conjectures and Refutations. Routledge.",
        "Berg, H. C., Brown, D. A. (1972). Chemotaxis in E. coli. Nature 239, 500–504.",
        "Schultz, W., Dayan, P., Montague, P. R. (1997). A Neural Substrate of Prediction and Reward. Science 275, 1593–1599.",
        "Viswanathan, G. M. et al. (1999). Optimizing the success of random searches. Nature 401, 911–914.",
        "Charnov, E. L. (1976). Optimal foraging, the marginal value theorem. Theoretical Population Biology 9, 129–136.",
        "McEwen, B. S. (1998). Stress, adaptation, and disease: Allostasis and allostatic load. Annals NYAS 840, 33–44.",
        "Axelrod, R., Hamilton, W. D. (1981). The Evolution of Cooperation. Science 211, 1390–1396.",
        "Nowak, M., Sigmund, K. (1993). Win-stay, lose-shift. Nature 364, 56–58.",
        "Press, W. H., Dyson, F. J. (2012). Iterated Prisoner's Dilemma contains strategies that dominate any evolutionary opponent. PNAS 109(26), 10409–10413.",
        "Sutton, R. S. (1988). Learning to predict by the methods of temporal differences. Machine Learning 3, 9–44.",
        "Friston, K. (2010). The free-energy principle: a unified brain theory? Nature Reviews Neuroscience 11, 127–138.",
    ]
    for i, ref in enumerate(refs, 1):
        add_para(doc, f"[{i}] {ref}")

    # Footer
    doc.add_paragraph()
    foot = doc.add_paragraph()
    foot.alignment = WD_ALIGN_PARAGRAPH.CENTER
    fr = foot.add_run("Generated by paper/generate_paper_docx.py — all numbers from results/*.csv")
    fr.italic = True
    fr.font.size = Pt(9)
    fr.font.color.rgb = RGBColor(100, 100, 100)

    return doc


def main():
    doc = build_doc()
    doc.save(OUTPUT)
    print(f"Wrote {OUTPUT}")


if __name__ == "__main__":
    main()
