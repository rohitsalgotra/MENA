# RIME | T1 and T2 worked record

**Scope.** The claim concerns the tested implementation in mena_pipeline_extended.py (class RIME, CEC/BBOB pipeline), supplementary I-C. This is not a reconstruction of every published RIME variant. The claim is that the complete update is structurally distinct within the declared reference scope.

## T1 • Complete

1. Minimize on the box [l,u]. Draw 30 independent uniform vectors using NumPy default_rng(seed), evaluate them and record the best value seen. The population, current scores, evaluation count e and best-so-far log constitute the state. There is no restart or learned parameter update.
2. At the start of each generation let b be the population row at the first minimum score. Define L = u−l and g = 1−e/B, with B = 10000d. The source selects b as a NumPy view. Population rows are overwritten in order, so b can change when that row is reached. Freezing a copy would change the coupling.
3. For each row x, draw an equiprobable branch and independent standard normal vector z. The soft branch writes b + 0.1g L ⊙ z. The hard branch draws independent Bernoulli(0.5) mask coordinates m and writes (1−m) ⊙ x + m ⊙ b + 0.05g L ⊙ z. Draw fresh random numbers for each row.
4. Clip the completed population coordinatewise to the box, replace the previous generation without greedy selection and evaluate sequentially up to B. The next guide uses the current population. The log retains the best observed value under strict improvement. Each objective call, including initialization, consumes one evaluation. A final incomplete batch stops at B.

## T2 • Conditional

Map the soft branch to elite-centered Gaussian sampling and the hard branch to independent coordinate copying followed by scaled Gaussian perturbation. The branch selector is a fixed mixture and g is a deterministic schedule conditional on expenditure. The shared guide and the update order belong to the state transition.

Compare three declared substitutions. N keeps the soft branch only, G replaces g by 0.5 and R uses coordinatewise uniform attraction x + U ⊙ (b−x). For a nondegenerate domain the hard branch can retain non-guide coordinates, G changes the noise scale except at half budget, and R cannot overshoot the guide in any coordinate. These observations distinguish particular replacements. They do not exhaust compositions with the same mixture, guide semantics, repair and accounting. No verified certificate of equivalence or separation against the full declared closure is supplied. Record T2 = Conditional and relation = open.

## Evidence trace

Section VI-D supplies median practical log effects 0.096, 0.868 and 2.155 in N/G/R order. These are inputs. All twelve layer mean shifts in expected/layers.csv are positive. The 131-cluster shifts are 0.731, 1.747 and 2.795. The corresponding 68-function shifts are 0.712, 1.719 and 2.781. All pass Holm correction. T3 is Supported. Stable terminal evidence supplies Moderate T5. The checkpoint controls do not establish portfolio-wide anytime robustness. Only runtime and evaluations are measured for T6. Median full-to-reduction runtime ratios are 1.215, 1.000 and 1.828. T4 is Descriptive (VI-E), T6 Partial (VI-F), T7 Documented with the parent archive (I-E).

N3 is unresolved. T2 remains open and no T4–T6 channel satisfies the substantive support requirement. The reported interpretation is mechanistically promising within these interventions. Performance evidence cannot resolve a structural mapping.
