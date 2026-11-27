# Label and leakage policy

1. Define the primary prediction timestamp before extracting features.
2. Exclude any result documented after the prediction timestamp from the baseline model.
3. Keep post-timestamp interventions and ED decisions for outcomes or separate dynamic models only.
4. Do not define the label using a treatment that was itself triggered by the prediction model in a prospective study without a causal analysis plan.
5. Prevent patient-level overlap across train, validation and test sets.
6. Use temporal holdout and, when feasible, external EMS-site validation.
7. Record whether each modality was unavailable, technically inadequate, refused, or simply not collected.
