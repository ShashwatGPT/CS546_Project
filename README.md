# Flow

Tool-Schema:

1. Type-Inferred (implement per popular Schema by inferring type, e.g. OpenAI, Anthropic, MCP) → a `Schema` subclass.
2. Atomize depending on custom Atomizer (we subclass per Schema) → atoms `u ∈ U_k`; the call contract (name, keys, types, required) is never an atom.
3. Depending on the scores/information/rules saved (Information), we select atoms of the pre-fixed kinds to delete for the given model (`Compressor`), since what a model can recover depends on its pre-training (We update the information a we go along in Compressor Async)
4. `Pipeline.run_pipeline()` runs one independent compression loop per `τ` concurrently.
5. Each loop deletes selected atoms, asks the LLM to regenerate from the compressed schema, and compares the generated schema with the original using `Judge`.
6. If the score meets `τ`, that schema becomes the current state and the loop repeats. If it fails, the last accepted state is returned. Results are cached per `(model, schema, τ)`.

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
- Each τ loop is bounded by `max_iterations`.
- No factory infers the schema type in step 1 yet.
