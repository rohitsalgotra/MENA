# Shared training example — NOT scored, DO NOT include in analysis

**Target:** proposal y=x+p(b-x), p in [0,1]. **Reference:** y=x+(1-(1-p))(b-x). The selection, repair, restart and evaluation schedule are not specified. No code or raw results are provided.

**Answer:** The proposal kernels are pointwise identical by arithmetic. T2 relation for the *proposal* is `equivalent_proved`, but complete optimizer equivalence remains `Unresolved` because selection, repair and stopping are absent. T1 is `Partial` or `Incomplete` depending on what else was supplied; T7 is `Incomplete` and N3 full claim gate must not pass.

**Training distinction:** Equality of a candidate-generation equation does not imply equality of all execution stages. In the 19 cases, evaluate the declared unit/claim scope explicitly and do not turn a partial equation into a full optimizer certificate. The coordinator should use this example for calibration before Stage 1 and record attendance.
