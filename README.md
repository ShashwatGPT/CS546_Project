# Flow

Tool-Schema:

1. Type-Inferred (implement per popular Schema by inferring type, e.g. OpenAI, Anthropic, MCP) → a `Schema` subclass.
2. Atomize depending on custom Atomizer (we subclass per Schema) → atoms `u ∈ U_k`; the call contract (name, keys, types, required) is never an atom.
3. Depending on the scores/information/rules saved (Information), we select atoms of the pre-fixed kinds to delete for the given model (`Compressor`), since what a model can recover depends on its pre-training (We update the information a we go along in Compressor Async)
4. Delete the selected atoms, then ask the LLM to regenerate the removed schema content.
5. A schema `Judge` compares the regenerated schema with the original and returns a score in [0, 1]. Keep it when the score is at least `τ`; repeat from that schema until no more atoms are selected, a candidate fails, or the iteration limit is reached.
6. The result is cached by `(model, schema, τ)`. `Pipeline.sweep` runs independent τ values concurrently and returns each schema, score, and acceptance state.
7. `Pipeline.evaluate` remains available to compare downstream tool calls separately.

# Components

| Step | Interface       | Default                               | File                  |
| ---- | --------------- | ------------------------------------- | --------------------- |
| 1    | `Schema`      | `ToolSchema`                        | `vgc/schema.py`     |
| 2    | `Atomizer`    | `ToolSchemaAtomizer`                | `vgc/atomizer.py`   |
| 3    | `Compressor`  | `KindCompressor`                    | `vgc/compressor.py` |
| 4    | `SchemaCache` | `InMemoryCache`                     | `vgc/cache.py`      |
| 5    | `ToolCaller`  | `LLMToolCaller`                     | `vgc/caller.py`     |
| 6    | `Judge`       | `SchemaJudge`, `ExactCallJudge`, `ArgumentJudge` | `vgc/judges.py`     |

`vgc/pipeline.py` wires them into the fixed workflow; extend by subclassing a component, never the pipeline.

```python
pipe = Pipeline(ToolSchemaAtomizer(), KindCompressor({"description_sentence"}), SchemaJudge(), InMemoryCache())
results = pipe.sweep(ToolSchema(json_schema), LLMToolCaller("qwen2.5-7b", model), [0.6, 0.75, 0.9])
```

# Open

- The "Information" in step 3 (per-atom scores from `Workflow.png`, or saved rules) is not yet an input to `Compressor.select`.
- Threshold sweeps and iterative regeneration use independent concurrent runs, bounded by `max_iterations`.
- No factory infers the schema type in step 1 yet.
