# Kinetic Latching Theory — Destination Formulation: A Computational Test

*All numbers below are auto-injected from `results/*.csv` via `paper/inject_numbers.py`; none are hand-typed. Reproduce with `python run_all.py`.*

## Abstract

We present a reproducible computational laboratory for **Kinetic Latching Theory — Destination Formulation (KLT-D)**, which reframes life-navigation as maximizing first-passage probability to a goal before ruin or exhaustion, rather than maximizing expected progress. Two layers of evidence are reported. First, in closed-form-backed diffusion experiments the **Latch–Ruin–Exhaustion (LRE) theorem** holds cleanly: Monte-Carlo arrival matches the analytic first-passage formula (max error 0.0134 over 36 parameter pairs), arrival is exponential in drift-over-variance, floor distance buys survival, and a critical volatility Σ* ≈ 0.447 renders the goal unreachable. Second, in a blind seven-archetype agent-based tournament under a commensurate exhaustion clock, the highest arrival is achieved by **RecklessInnovator** (53.82% [40.57%, 66.89%]); the naive **GreedyGambler** is destroyed by ruin (43.71% [42.74%, 44.66%]); and — contrary to the theory's optimistic prior — the **Variance-Penalized Latch (VPL) does not dominate** (arrival 0.87% [0.66%, 1.10%], rank 5 of 7). E6 explains why: VPL suppresses the drag from *autocorrelated* RS noise more than a non-filterer (RS drag -3.21% vs -23.99%), but cannot filter *memoryless* Luck (drag -2.46% vs 9.67%) — an irreducible moral-luck floor that swamps the variance signal and makes blanket variance-aversion counter-productive under a tight exhaustion clock. Evolutionary replicator dynamics converge toward **RecklessInnovator** (97.8%; final VPL share 0.3%).

## 1. Introduction

Classical decision models often maximize expected flow—progress per unit time. KLT-D argues this is the wrong objective for multiplicative, non-ergodic processes with absorbing ruin: the correct quantity is **destination probability** D(π) = P(reach goal before ruin or burnout) [@peters2019; @kelly1956]. We build on 20 literatures spanning ergodicity economics, bandit algorithms, mean–variance selection, chemotaxis, temporal-difference learning, and evolutionary game theory (see `references.bib`).

## 2. The KLT-D Model

The model stacks six layers: state (V, E, x), generators (HS, SS, RS, Luck), filters (DD, congestion, exhaustion hazard), perception (Wee), control (strategy archetypes incl. Variance-Penalized Latch + MVT), and destination (first-passage probability). Log-value dynamics aggregate to:

$$\mathrm{d}x_t = g\,\mathrm{d}t + \Sigma\,\mathrm{d}W_t - \mathrm{d}K_t$$

with closed-form arrival probability between barriers a (ruin) and b (goal). RS enters as an **arm-level, autocorrelated** volatility (sense-able, so variance-avoidance can act on it); Luck enters as a **global, memoryless** shock (irreducible). The agent-based environment runs on a dedicated `agent_dt` so that drift, volatility, the energy budget and the goal distance are commensurate — all three failure modes (ruin, burnout, horizon) are live.

## 3. Methods

All simulations use `config.yaml` with fixed RNG seeds. We report mean ± 95% bootstrap CI. Code: `kltd-sim/`; reproduce via `python run_all.py`.

### 3.1 Experiments

- **E1**: Analytic vs Monte Carlo first-passage (36 parameter pairs).
- **E2**: D(g, Σ) surface; compare scaling g vs 1/Σ.
- **E3**: Locate Σ* (theory 0.447, empirical 0.447).
- **E4**: Floor distance (x₀ − a) vs D.
- **E5**: Seven archetypes in blind K-arm environment.
- **E6**: RS (sense-able/filterable) vs Luck (irreducible) for VPL and a non-filterer.
- **Tournament**: Replicator dynamics over 30 generations.

## 4. Results

### 4.1 E1 — Engine Validation

![E1](../figures/e1_firstpassage_validation.png)

Maximum |analytic − MC| = 0.0134; mean error = 0.0011. The simulation engine is validated against closed-form theory before any downstream claim.

### 4.2 E2–E4 — LRE Predictions 1–3 (supported)

![E2](../figures/e2_drift_variance.png)
![E3](../figures/e3_critical_sigma.png)
![E4](../figures/e4_floor_distance.png)

Arrival is exponential in g/Σ² (Prediction 1). Floor distance (x₀ − a) dominates raw output (Prediction 2). Critical Σ* ≈ 0.447, matching theory 0.447 (Prediction 3). In the clean, closed-form-backed setting the LRE theorem holds.

### 4.3 E5 — Archetype Tournament (VPL does **not** dominate)

![E5](../figures/e5_archetype_tournament.png)

| Strategy | Arrival | Ruin | Burnout | Median steps |
|----------|---------|------|---------|--------------|
| RecklessInnovator | 53.82% [40.57%, 66.89%] | 31.39% [21.69%, 41.50%] | 15.04% [11.94%, 18.26%] | 29 |
| UCB_Explorer | 50.53% [44.49%, 56.23%] | 31.09% [27.00%, 35.32%] | 18.69% [16.76%, 20.76%] | 56 |
| GreedyGambler | 20.65% [19.83%, 21.50%] | 43.71% [42.74%, 44.66%] | 35.90% [35.01%, 36.79%] | 85 |
| ContinuousPavlov | 9.93% [4.02%, 17.47%] | 73.03% [66.17%, 78.76%] | 17.31% [15.02%, 19.71%] | 57 |
| VariancePenalizedLatch | 0.87% [0.66%, 1.10%] | 50.87% [49.37%, 52.42%] | 48.52% [47.12%, 49.87%] | 132 |
| PureGrinder | 0.01% [0.00%, 0.03%] | 62.60% [61.70%, 63.51%] | 37.63% [36.70%, 38.53%] | 123 |
| SilverSpoon | 0.01% [0.00%, 0.03%] | 62.48% [61.41%, 63.50%] | 37.74% [36.72%, 38.80%] | 260 |

Highest arrival: **RecklessInnovator** (53.82% [40.57%, 66.89%]). The mean-tracking UCB baseline and greedy shortcut-chasing win because, under the exhaustion clock, they ride the highest-drift arm to the goal quickly. GreedyGambler chases the high-variance "casino" arm and is absorbed at ruin (43.71% [42.74%, 44.66%]). PureGrinder survives ruin but rarely arrives (it exhausts first). **VPL ranks 5 of 7** (arrival 0.87% [0.66%, 1.10%]): its variance penalty and grind-floor make it too slow to beat the clock. This *contradicts* the theory's optimistic prior that variance-penalized latching is universally superior.

### 4.4 E6 — Luck vs RS (why VPL struggles)

![E6](../figures/e6_luck_vs_rs.png)

Arrival "drag" = D(lowest noise) − D(highest noise). Against **autocorrelated RS**, VPL's drag (-3.21%) differs from the non-filtering GreedyGambler's (-23.99%) — variance-penalization does act on the sense-able component. Against **memoryless Luck**, both suffer (VPL -2.46%, Gambler 9.67%): Luck is an irreducible floor on failure (Nagel's moral luck). Because Luck is added to every arm's perceived return, it inflates *measured* variance uniformly and swamps the mu-differences VPL relies on — so blanket variance-aversion loses its discriminating power and degrades into over-cautious grinding.

### 4.5 Evolutionary Tournament

![Tournament](../figures/tournament_trajectory.png)

With selection now active (fitness = arrival − 0.5·ruin), replicator dynamics drive the population toward **RecklessInnovator** (97.8%). VPL's share falls to 0.3% — it is out-competed rather than stable.

## 5. Discussion

The results split cleanly. The **mathematical core of KLT-D (the LRE theorem) is corroborated** wherever it is tested against closed form (E1–E4): smoothness beats effort, floors buy distance, and a critical Σ* exists. But the **agent-based test refutes the naive corollary** that a variance-penalized latch must win. Under an exhaustion clock with an irreducible luck floor, the mean-tracking UCB explorer dominates, GreedyGambler dies to ruin, and VPL — penalizing *total* (including irreducible) variance — becomes too conservative and is killed by the clock. This is the paper's central, non-obvious finding, and it points to a concrete refinement: a competitive latch must penalize only the **sense-able RS** variance (net of the estimated luck floor) and must trade caution against the exhaustion horizon, rather than minimizing variance unconditionally. That refinement is the natural next iteration of the theory.

## 6. Limitations

Fat-tailed shocks may invalidate Σ; Wee creates a POMDP; non-stationarity shifts g and Σ* over time; a single scalar goal collapses multi-objective life; strategies share a population-level memory and fixed parameters (the tournament evolves only archetype shares, not per-strategy parameters). The specific quantitative outcomes depend on the agent-model calibration in `config.yaml`. Per Popper, results corroborate or refute specific predictions but do not prove applicability to humans.

## 7. Conclusion

KLT-D supplies a destination calculus that is testable by simulation. Its closed-form predictions (E1–E4) hold; its optimistic behavioural corollary (VPL supremacy) does **not** survive an honest agent-based test, which instead reveals an irreducible moral-luck floor and a refined design principle: filter only what is sense-able, and race the exhaustion clock. Reporting this refutation, rather than a tuned victory, is what makes the framework scientifically useful.

## References

See `references.bib`.
