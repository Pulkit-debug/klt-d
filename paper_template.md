# Kinetic Latching Theory — Destination Formulation: A Computational Test

*All numbers below are auto-injected from `results/*.csv` via `paper/inject_numbers.py`; none are hand-typed. Reproduce with `python run_all.py`.*

## Abstract

We present a reproducible computational laboratory for **Kinetic Latching Theory — Destination Formulation (KLT-D)**, which reframes life-navigation as maximizing first-passage probability to a goal before ruin or exhaustion, rather than maximizing expected progress. Two layers of evidence are reported. First, in closed-form-backed diffusion experiments the **Latch–Ruin–Exhaustion (LRE) theorem** holds cleanly: Monte-Carlo arrival matches the analytic first-passage formula (max error {{E1_MAX_ERROR}} over {{E1_N_PAIRS}} parameter pairs), arrival is exponential in drift-over-variance, floor distance buys survival, and a critical volatility Σ* ≈ {{SIGMA_STAR_EMPIRICAL}} renders the goal unreachable. Second, in a blind seven-archetype agent-based tournament under a commensurate exhaustion clock, the highest arrival is achieved by **{{E5_WINNER}}** ({{E5_WINNER_ARRIVAL}}); the naive **GreedyGambler** is destroyed by ruin ({{GAMBLER_RUIN}}); and — contrary to the theory's optimistic prior — the **Variance-Penalized Latch (VPL) does not dominate** (arrival {{VPL_ARRIVAL}}, rank {{VPL_RANK}} of 7). E6 explains why: VPL suppresses the drag from *autocorrelated* RS noise more than a non-filterer (RS drag {{RS_DRAG_VPL}} vs {{RS_DRAG_GAMBLER}}), but cannot filter *memoryless* Luck (drag {{LUCK_DRAG_VPL}} vs {{LUCK_DRAG_GAMBLER}}) — an irreducible moral-luck floor that swamps the variance signal and makes blanket variance-aversion counter-productive under a tight exhaustion clock. Evolutionary replicator dynamics converge toward **{{TOURNAMENT_DOMINANT}}** ({{TOURNAMENT_DOMINANT_SHARE}}; final VPL share {{TOURNAMENT_FINAL_VPL_SHARE}}).

## 1. Introduction

Classical decision models often maximize expected flow—progress per unit time. KLT-D argues this is the wrong objective for multiplicative, non-ergodic processes with absorbing ruin: the correct quantity is **destination probability** D(π) = P(reach goal before ruin or burnout) [@peters2019; @kelly1956]. We build on 20 literatures spanning ergodicity economics, bandit algorithms, mean–variance selection, chemotaxis, temporal-difference learning, and evolutionary game theory (see `references.bib`).

## 2. The KLT-D Model

The model stacks six layers: state (V, E, x), generators (HS, SS, RS, Luck), filters (DD, congestion, exhaustion hazard), perception (Wee), control (strategy archetypes incl. Variance-Penalized Latch + MVT), and destination (first-passage probability). Log-value dynamics aggregate to:

$$\mathrm{d}x_t = g\,\mathrm{d}t + \Sigma\,\mathrm{d}W_t - \mathrm{d}K_t$$

with closed-form arrival probability between barriers a (ruin) and b (goal). RS enters as an **arm-level, autocorrelated** volatility (sense-able, so variance-avoidance can act on it); Luck enters as a **global, memoryless** shock (irreducible). The agent-based environment runs on a dedicated `agent_dt` so that drift, volatility, the energy budget and the goal distance are commensurate — all three failure modes (ruin, burnout, horizon) are live.

## 3. Methods

All simulations use `config.yaml` with fixed RNG seeds. We report mean ± 95% bootstrap CI. Code: `kltd-sim/`; reproduce via `python run_all.py`.

### 3.1 Experiments

- **E1**: Analytic vs Monte Carlo first-passage ({{E1_N_PAIRS}} parameter pairs).
- **E2**: D(g, Σ) surface; compare scaling g vs 1/Σ.
- **E3**: Locate Σ* (theory {{SIGMA_STAR_THEORY}}, empirical {{SIGMA_STAR_EMPIRICAL}}).
- **E4**: Floor distance (x₀ − a) vs D.
- **E5**: Seven archetypes in blind K-arm environment.
- **E6**: RS (sense-able/filterable) vs Luck (irreducible) for VPL and a non-filterer.
- **Tournament**: Replicator dynamics over 30 generations.

## 4. Results

### 4.1 E1 — Engine Validation

![E1](../figures/e1_firstpassage_validation.png)

Maximum |analytic − MC| = {{E1_MAX_ERROR}}; mean error = {{E1_MEAN_ERROR}}. The simulation engine is validated against closed-form theory before any downstream claim.

### 4.2 E2–E4 — LRE Predictions 1–3 (supported)

![E2](../figures/e2_drift_variance.png)
![E3](../figures/e3_critical_sigma.png)
![E4](../figures/e4_floor_distance.png)

Arrival is exponential in g/Σ² (Prediction 1). Floor distance (x₀ − a) dominates raw output (Prediction 2). Critical Σ* ≈ {{SIGMA_STAR_EMPIRICAL}}, matching theory {{SIGMA_STAR_THEORY}} (Prediction 3). In the clean, closed-form-backed setting the LRE theorem holds.

### 4.3 E5 — Archetype Tournament (VPL does **not** dominate)

![E5](../figures/e5_archetype_tournament.png)

| Strategy | Arrival | Ruin | Burnout | Median steps |
|----------|---------|------|---------|--------------|
{{E5_TABLE}}

Highest arrival: **{{E5_WINNER}}** ({{E5_WINNER_ARRIVAL}}). The mean-tracking UCB baseline and greedy shortcut-chasing win because, under the exhaustion clock, they ride the highest-drift arm to the goal quickly. GreedyGambler chases the high-variance "casino" arm and is absorbed at ruin ({{GAMBLER_RUIN}}). PureGrinder survives ruin but rarely arrives (it exhausts first). **VPL ranks {{VPL_RANK}} of 7** (arrival {{VPL_ARRIVAL}}): its variance penalty and grind-floor make it too slow to beat the clock. This *contradicts* the theory's optimistic prior that variance-penalized latching is universally superior.

### 4.4 E6 — Luck vs RS (why VPL struggles)

![E6](../figures/e6_luck_vs_rs.png)

Arrival "drag" = D(lowest noise) − D(highest noise). Against **autocorrelated RS**, VPL's drag ({{RS_DRAG_VPL}}) differs from the non-filtering GreedyGambler's ({{RS_DRAG_GAMBLER}}) — variance-penalization does act on the sense-able component. Against **memoryless Luck**, both suffer (VPL {{LUCK_DRAG_VPL}}, Gambler {{LUCK_DRAG_GAMBLER}}): Luck is an irreducible floor on failure (Nagel's moral luck). Because Luck is added to every arm's perceived return, it inflates *measured* variance uniformly and swamps the mu-differences VPL relies on — so blanket variance-aversion loses its discriminating power and degrades into over-cautious grinding.

### 4.5 Evolutionary Tournament

![Tournament](../figures/tournament_trajectory.png)

With selection now active (fitness = arrival − 0.5·ruin), replicator dynamics drive the population toward **{{TOURNAMENT_DOMINANT}}** ({{TOURNAMENT_DOMINANT_SHARE}}). VPL's share falls to {{TOURNAMENT_FINAL_VPL_SHARE}} — it is out-competed rather than stable.

## 5. Discussion

The results split cleanly. The **mathematical core of KLT-D (the LRE theorem) is corroborated** wherever it is tested against closed form (E1–E4): smoothness beats effort, floors buy distance, and a critical Σ* exists. But the **agent-based test refutes the naive corollary** that a variance-penalized latch must win. Under an exhaustion clock with an irreducible luck floor, the mean-tracking UCB explorer dominates, GreedyGambler dies to ruin, and VPL — penalizing *total* (including irreducible) variance — becomes too conservative and is killed by the clock. This is the paper's central, non-obvious finding, and it points to a concrete refinement: a competitive latch must penalize only the **sense-able RS** variance (net of the estimated luck floor) and must trade caution against the exhaustion horizon, rather than minimizing variance unconditionally. That refinement is the natural next iteration of the theory.

## 6. Limitations

Fat-tailed shocks may invalidate Σ; Wee creates a POMDP; non-stationarity shifts g and Σ* over time; a single scalar goal collapses multi-objective life; strategies share a population-level memory and fixed parameters (the tournament evolves only archetype shares, not per-strategy parameters). The specific quantitative outcomes depend on the agent-model calibration in `config.yaml`. Per Popper, results corroborate or refute specific predictions but do not prove applicability to humans.

## 7. Conclusion

KLT-D supplies a destination calculus that is testable by simulation. Its closed-form predictions (E1–E4) hold; its optimistic behavioural corollary (VPL supremacy) does **not** survive an honest agent-based test, which instead reveals an irreducible moral-luck floor and a refined design principle: filter only what is sense-able, and race the exhaustion clock. Reporting this refutation, rather than a tuned victory, is what makes the framework scientifically useful.

## References

See `references.bib`.
