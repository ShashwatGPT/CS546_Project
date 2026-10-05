# Flow

Tool-Schema:

1. Type-Inferred (implement per popular Schema by inferring type, e.g. OpenAI, Anthropic, MCP) → a `Schema` subclass.
2. Atomize depending on custom Atomizer (we subclass per Schema) → atoms `u ∈ U_k`; the call contract (name, keys, types, required) is never an atom.
3. `Compressor` selects candidate atoms independently of `τ`.
4. For every atom, remove only that atom, ask the model to regenerate it from the remaining schema, and have `Judge` score the reconstruction. Scores are cached per model and schema.
5. `Pipeline.run_pipeline()` sweeps `τ` concurrently. Each threshold removes compressor-selected atoms whose individual score is at least `τ`; thresholding the score table makes no additional model calls.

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
results = pipe.run_pipeline(ToolSchema(json_schema), LLMToolCaller("qwen2.5-7b", model), [0.6, 0.75, 0.9])
```

# Open

- The "Information" in step 3 (per-atom scores from `Workflow.png`, or saved rules) is not yet an input to `Compressor.select`.
- The caller's regeneration path still needs enforcement that no tools or external sources are available.
- No factory infers the schema type in step 1 yet.
