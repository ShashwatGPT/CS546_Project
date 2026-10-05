# Verifier-Gated Tool-Schema Compression

The schema, atomizer, compressor, model caller, judge, and cache are abstract interfaces. The reusable `Pipeline` implementation wires them together; dataset-specific behavior belongs in subclasses of those interfaces or of `Pipeline`.

The components preserve the intended flow:

1. Atomize a schema into independently removable atoms.
2. For each atom, hide only that atom, regenerate it from the remaining schema using a caller with tools and external retrieval disabled, and score its fidelity.
3. Select candidate atoms independently of `τ`.
4. Apply `τ` to the score table to seed a bounded beam search. The beam adds one atom at a time, jointly rechecks every atom already selected for deletion, and keeps the candidates with the most safe deletions. Single-atom score tables are reused across thresholds; joint interaction checks are cached by candidate deletion set.

`Pipeline.run_pipeline()` is the orchestration entry point. Implement the dataset-specific components by subclassing `Schema`, `Atomizer`, `Compressor`, `ToolCaller`, `Judge`, and `SchemaCache`; subclass `Pipeline` when a dataset needs custom orchestration. `beam_width` controls how many deletion candidates are retained at each step.
