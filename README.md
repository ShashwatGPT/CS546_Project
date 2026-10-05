# Verifier-Gated Tool-Schema Compression

This repository currently defines abstract interfaces only. Concrete schemas, atomizers, compressors, model callers, judges, caches, and pipeline implementations are intentionally deferred.

The interfaces preserve the intended flow:

1. Atomize a schema into independently removable atoms.
2. For each atom, hide only that atom, regenerate it from the remaining schema, and score its fidelity.
3. Select candidate atoms independently of `τ`.
4. Apply `τ` to the score table to produce a compressed schema; sweeping thresholds should reuse those scores.

`Pipeline.run_pipeline()` is the abstract orchestration entry point. Implement components by subclassing `Schema`, `Atomizer`, `Compressor`, `ToolCaller`, `Judge`, and `SchemaCache`, then implement `Pipeline`.
