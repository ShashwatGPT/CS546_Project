# Flow

Tool-Schema:

1. Type-Inferred (implement per popular Schema by inferring type, e.g. OpenAI, Anthropic, MCP) → a `Schema` subclass.
2. Atomize depending on custom Atomizer (we subclass per Schema) → atoms `u ∈ U_k`; the call contract (name, keys, types, required) is never an atom.
3. Depending on the scores/information/rules saved (Information), we select atoms of the pre-fixed kinds to delete for the given model (`Compressor`), since what a model can recover depends on its pre-training (We update the information a we go along in Compressor Async)
4. Delete the selected atoms → compressed schema `Σ_k(τ)`, cached as `(model, schema) → compressed schema` so each tool is compressed once per model.
5. The LLM gets the compressed schema and the query and produces a tool call (`ToolCaller`).
6. A `Judge` compares it with the tool call made from the original schema; the score in [0, 1] says whether the deletion was safe.
7. Sweep `τ` (aggression): lower `τ` deletes more; report accuracy vs. tokens saved.

# Components

| Step | Interface       | Default                               | File                  |
| ---- | --------------- | ------------------------------------- | --------------------- |
| 1    | `Schema`      | `ToolSchema`                        | `vgc/schema.py`     |
| 2    | `Atomizer`    | `ToolSchemaAtomizer`                | `vgc/atomizer.py`   |
| 3    | `Compressor`  | `KindCompressor`                    | `vgc/compressor.py` |
| 4    | `SchemaCache` | `InMemoryCache`                     | `vgc/cache.py`      |
| 5    | `ToolCaller`  | `LLMToolCaller`                     | `vgc/caller.py`     |
| 6    | `Judge`       | `ExactCallJudge`, `ArgumentJudge` | `vgc/judges.py`     |

`vgc/pipeline.py` wires them into the fixed workflow; extend by subclassing a component, never the pipeline.

```python
pipe = Pipeline(ToolSchemaAtomizer(), KindCompressor({"description_sentence"}), ExactCallJudge(), InMemoryCache())
score = pipe.evaluate(ToolSchema(json_schema), LLMToolCaller("qwen2.5-7b", model), "book a meeting at 3pm")
```

Tests: `python3 -m unittest test_vgc.py`

# Open

- The "Information" in step 3 (per-atom scores from `Workflow.png`, or saved rules) is not yet an input to `Compressor.select`.
- The judge score does not yet decide what gets cached (gate: cache only if score ≥ `τ`).
- No factory infers the schema type in step 1 yet.
