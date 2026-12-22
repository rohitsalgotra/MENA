# Worked T1/T2 example: DE/rand/1/bin, exact rewrite and sign-coupling

**Purpose:** Example of a complete operator audit and two demonstrably reducible updates. This is not an experimental claim that every DE variant is equivalent, nor a historical novelty comparison.

Let a bounded minimization task have feasible domain Omega, dimension d, population `X_t = {x_1,...,x_N}`, scale `F > 0`, binomial crossover rate `CR in [0,1]`, and cumulative objective evaluations `b_t`. The state is `Z_t=(X_t, M_t, theta_t, E_t, b_t)`. For classical fixed-parameter DE/rand/1/bin, `M_t` contains the incumbent best and evaluation log; `theta_t=(F,CR)` is fixed. Initialize N candidates from a declared distribution. For a target individual `i`, sample three mutually distinct indices `r1,r2,r3`, all different from i, uniformly. Generate donor

`v_i = x_{r1} + F(x_{r2} - x_{r3})`.

Sample a forced dimension `j_rand` uniformly in {1,...,d}, independent uniforms `u_j`. Define binomial trial `y_{ij}=v_{ij}` if `(u_j < CR or j == j_rand)` and `x_{ij}` otherwise. Apply prespecified repair H to obtain `y'_i`. Evaluate `f(y'_i)`, increase evaluation count by one, and greedily select `x'_i=y'_i` if `f(y'_i) <= f(x_i)`, else retain `x_i`, with explicit tie policy. Update the best-so-far memory. Restart = none; stop when budget or stated stopping condition is reached. This provides all seven T1 dimensions: initialization, generation, selection, memory, parameterization, repair, budget/stopping.

The equivalent algebraic implementation uses

`v_i' = x_{r1} + F*x_{r2} - F*x_{r3}`.

By distributivity, `v_i'=v_i` for every state, random-index draw and scalar F (up to floating-point rounding). With identical crossover uniforms, repair, evaluation schedule and tie-handling, the complete transition kernels agree. T2 status is **Resolved / equivalent_proved**, not distinct.

A second equivalent implementation writes

`v_i''=x_{r1} - F(x_{r3}-x_{r2})`.

Here the equality is pointwise even without exchanging the sampled indices, again by distributivity. Separately, `x_{r1}+F(x_{r3}-x_{r2})` without changing the sign has the *same distribution* as the original donor only because the ordered `(r2,r3)` pairs are exchangeable under the declared uniform sampling. That last claim can fail if the implementation uses asymmetric index-selection policies. Hence a complete T2 record must identify whether equality is pathwise or merely distributional.

**Structural verdict:** An algebraic rewrite or source-variable renaming is not a new mechanism; if all other operators and accounting are preserved, no N3 claim follows. T3 can be conducted for performance QA, but even if noisy finite-run data show a numerical advantage it cannot undo the proven transition-kernel identity. Any detected difference must trigger an RNG/boundary/implementation audit.

**Relative-positive contrast:** A DE difference-vector kernel depends on the geometry of *other* population members. The *restricted* reference class of best-attraction-only operators, `x_i + U * (best-x_i)` with U independent of nonbest difference geometry, has equal candidate distributions on two populations sharing `(x_i,best)` but differing in other members. A DE kernel can have different donor distributions on those populations. That is a structural witness against this explicitly restricted reference class. It does *not* prove historical originality of DE, nor distinction from a reference class that already includes DE or all stateful mixture kernels.

Artifacts required: exact reference code, revised code, population-state witness, mapping proof, unit tests, RNG coupling table, H/selection/budget checklist, code versions, and assessor worksheet. The included smoke script `tools/operator_control_smoke.py` checks donor algebra only, not complete end-to-end transition equivalence.
