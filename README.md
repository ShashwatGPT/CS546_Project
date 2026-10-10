# Verifier-Gated Tool-Schema Compression

The schema, atomizer, compressor, model caller, judge, and cache are abstract interfaces. The reusable `Pipeline` implementation wires them together; dataset-specific behavior belongs in subclasses of those interfaces or of `Pipeline`.

The components preserve the intended flow:

1. Atomize a schema into independently removable atoms.
2. For each atom, hide only that atom, regenerate it from the remaining schema using a caller with tools and external retrieval disabled, and score its fidelity.
3. Select candidate atoms independently of `τ`.
4. Apply `τ` to the score table with the independent rule: delete every atom whose own score is at least `τ`, keeping only the coarsest passing atoms (a passing parent replaces its children, and a failing parent leaves its passing children as the finer cut). If every child of a parent passes but the parent does not, the lowest-scoring child is kept, so deleting the children never empties a parent whose own score failed. Every atom is scored once, so a `τ` sweep needs no extra model calls.

An optional joint-safety beam search (`use_beam=True`, off by default) additionally requires the whole deletion set to pass a joint check. It adds one atom at a time, rechecks every atom already selected for deletion with all of them removed together, and keeps the sets that save the most characters, using joint fidelity to break ties. Joint interaction checks are cached by deletion set. `beam_width` controls how many candidates are kept at each step.

`Pipeline.run_pipeline()` is the orchestration entry point. Implement the dataset-specific components by subclassing `Schema`, `Atomizer`, `Compressor`, `ToolCaller`, `Judge`, and `SchemaCache`; subclass `Pipeline` when a dataset needs custom orchestration.

## Atomization (`vgc/tool_schema.py`, `vgc/tool_atomizer.py`)

Compression applies to the tool-selection step only: the model sees compressed schemas to choose a tool, and gets the complete original schema when it uses the tool. Each atom is masked in turn, regenerated closed-book, and judged; an atom is deleted when its score is at least `τ` and kept when it is below.

`ToolSchema` and `ToolSchemaAtomizer` are the concrete implementation. BFCL and RoTBench give each tool as a JSON schema of this shape:

```
{"name": str, "description": str,
 "parameters": {"type": "object" | "dict", "properties": {...}, "required": [...]}}
```

BFCL writes the parameters `type` as `"dict"` and RoTBench as `"object"`. MetaTool ships only natural-language descriptions (a map from tool name to description, with no parameter schema), so each MetaTool tool is wrapped as `{"name": ..., "description": ...}` and only its description atoms apply. `ToolSchema(data)` needs a string `name`; `ToolSchemaAtomizer()` takes no required arguments.

```python
atomizer = ToolSchemaAtomizer()
schema = ToolSchema(tool_dict)
atoms = atomizer.atomize(schema)                 # list[Atom], parents before children
compressed = atomizer.delete(schema, [atoms[3]])  # the compressed schema; the original is unchanged
masked = atomizer.mask(schema, [atoms[3]])        # the same removal, with a marker where it was
```

**Atoms form a tree.** `Atom` carries `path`, `kind`, `level` (depth), `parent` (path of the containing atom, `None` for a root) and `span` (sentence offsets). Deleting an atom deletes everything under it; `children_of` and `roots` navigate the tree.

| Component | Level 0 atom | Finer children |
| --------- | ------------ | -------------- |
| Tool description | `description` | `description_sentence` |
| Parameter description | `param_description` | `param_description_sentence` |
| Enum | `enum` | `enum_value` |
| Default | `default` | none (a value is one claim) |
| Optional property | `optional_property` | its own components, one level deeper |

- Children exist only when a component has two or more parts, so no child duplicates its parent.
- The call contract is never an atom and is never removed: the tool name, `type`, `required`, and every property key with its type. A required property's description, enum and default are atoms. An optional property is an atom whose content, everything but its key and type, can be removed, so the model still sees that the parameter exists.
- Siblings never overlap. `delete` and `mask` drop any atom already covered by a deleted ancestor, so a deletion set is order-independent and nothing is removed twice. Deleting a sentence leaves the rest of the text unchanged.
- Both raise `ValueError` if an atom no longer matches the schema it is applied to.

**`delete` removes an atom wholly.** Once an atom passes the `τ` gate, nothing of it stays in the compressed schema: not a head, not a marker. Removing the last sentence of a description drops the `description` key.

**`mask` is what the model sees when regenerating an atom.** Each removed piece leaves a marker that says where to fill in; with `mask_with_kind` (on by default) it also says what, as in `[MASK:enum_value]`, and with it off the marker is a plain `[MASK]`. A text atom also keeps its first `keep_fraction` of words (default 15%, at least one) ahead of the marker, so the model knows what the text was about: `"Visibility is default, public, or private."` is shown as `"Visibility [MASK:param_description_sentence]"`. This head is only a hint in the masked prompt. `Pipeline` scores atoms on the masked schema and builds the final schema with `delete`; `Atomizer.mask` defaults to `delete` for atomizers with no marker.

| Removed | `mask` shows (kind on) | `delete` leaves |
| ------- | ---------------------- | --------------- |
| Sentence or description | the head, then `[MASK:description_sentence]` | nothing |
| One enum value | `["default", "[MASK:enum_value]", "private"]` | the list without it |
| Enum, default | the key with `[MASK:enum]` as its value | the key is gone |
| Optional property | its key and `type`, with `[MASK:optional_property]` as the description | its key and `type`, nothing else |

## Closed-book regeneration prompt (`vgc/prompts.py`)

`closed_book_prompt(masked_schema, atom, marker)` builds the prompt that asks an LLM to rebuild one removed piece. It shows the masked schema as JSON, names the piece by a readable location (`parameters.properties.visibility.enum[1]` or `description (sentence 2)`), says what kind of piece it is, states that no tools or retrieval are available, and fixes the reply format for the kind: plain text for descriptions and sentences, a JSON list for an enum, a single JSON value for an enum value or default, and a JSON object for an optional property. Text atoms keep a few leading words before the marker, and the prompt asks for the complete piece including them. When several pieces are masked at once, the location says which one to rebuild. `parse_regeneration(reply, atom)` turns the reply into the value the judge compares; a reply that should be JSON but is not comes back as plain text and scores low. `py examples/demo_prompt.py` prints the full prompts.

**Marker choice.** The marker is a string inside the JSON, so the masked schema stays valid JSON and models read it as a placeholder. What makes a placeholder work is mostly that the prompt names it and says what to do with it, so the exact characters matter less than that. `[MASK]` is familiar from cloze-style text, and `___` blanks and `<missing>` are alternatives. None has been measured here. Native fill-in-the-middle tokens only help models trained with them, which are code models; the planned models (Qwen2.5-7B, Llama-3.1-8B, GPT-4.1-mini) are general chat models. The marker text is set by `mask_marker` and `mask_kind_marker`, and `mask_with_kind` turns the kind off.

## Statistics (`vgc/stats.py`)

Functions over the per-atom score tables that `Pipeline.run_pipeline` returns (`result.atom_scores`), organised by the research questions. Each returns flat rows that print with `render_table` and export with `to_csv`; `report(entries, atomizer, taus)` prints everything. An entry is `(schema, scores)`. Sizes are characters until real LLM calls report token usage, and `stats_taus` in the config sets the thresholds for the pass rates.

| Question | Function | What it gives |
| -------- | -------- | ------------- |
| RQ1: which components are redundant | `kind_table` | per atom kind: count, mean, median, min, max score, share passing each `τ`, and mean size |
| | `level_table` | the same per tree level |
| | `histogram` | how scores spread over [0, 1], overall or for one kind |
| | `parent_child` | parent score against the mean of its children, and how often every child passes while the parent fails, which is where the weakest child is kept |
| RQ2: accuracy against compression | `sweep_table` | per `τ`: atoms deleted by kind, characters before and after, fraction saved. Join with accuracy from the evaluation harness. |
| | `plateaus` | the flat stretches of the sweep, where compression does not change |
| RQ3: compressibility against name familiarity | `tool_table` | per tool: atom count, mean score, saving at each `τ`, and `compressibility`, the mean saving over the grid |
| | `spearman` | rank correlation, for `compressibility` against peakedness |

`sweep_table` reproduces exactly what the pipeline deletes under the independent rule; a test checks the two agree. `atoms_deleted` can fall as `τ` falls, because a coarse atom that starts passing replaces its several children. `py examples/demo_stats.py` prints the report on synthetic scores, to show the format.

## Why the independent rule is the default

**Independent rule.** An atom is deleted when its own score is at least `τ`. Scores are computed once, so as `τ` falls atoms drop out one at a time in order of score. Compression never falls as `τ` falls, and the curve is as fine as the `τ` grid.

**Dependent atoms.** Two atoms can each be recoverable only from the other, such as the visibility description and its enum. Each scores high alone, so the independent rule deletes each at its own `τ`. If the scores differ (say 0.95 and 0.92) a slow sweep deletes one first and the other at a lower `τ`, and the accuracy drop at the second step exposes the dependency. Pick a `τ` just above it. If the scores tie, both go at the same `τ`; a finer grid does not separate them, but the drop is still attributable to that step.

**The flat limit with a joint check.** With `use_beam=True` a set is accepted only if its joint score is at least `τ`. For a dependent pair the joint score is near 0, because each reconstruction loses its only source, so the pair is blocked until `τ` falls to that score. Compression then stays flat from `τ=1` down to that point and jumps at the end. Sweeping `τ` more finely cannot change this, since the joint scores are fixed by the model and judge. The independent rule has no such plateau but gives no guarantee; the accuracy curve is what reveals unsafe deletions, which is what the sweep is for.

**Workflow.** Sweep the default grid (`tau_grid(1.0, 0.0, 0.05)`), find where accuracy starts to fall, then refine only that range, for example `tau_grid(0.95, 0.85, 0.005)`. The extra grid points reuse the stored scores.

## Hyperparameters

All tunable values live in one file, `vgc/config.py` (`HYPERPARAMETERS`): the default `τ` sweep grid (`tau_sweep`; `τ` is swept at test time, not fixed, and `tau_grid(start, stop, step)` builds or refines a grid), `use_beam` and `beam_width`, `max_workers`, the sentence-splitter abbreviations, `keep_fraction`, `mask_with_kind` and the mask markers, the peakedness settings, and the models and datasets to evaluate. `Pipeline` and `ToolSchemaAtomizer` read their defaults from it; override per run with `dataclasses.replace(HYPERPARAMETERS, beam_width=8)` or constructor arguments such as `ToolSchemaAtomizer(keep_fraction=0.2, mask_with_kind=False)`. The sweep step is a placeholder, and the peakedness, model and dataset entries are not consumed by code yet.

## Local model + MetaTool experiment

The new runner, `examples/run_metatool.py`, uses a local OpenAI-compatible chat endpoint. It requires no additional Python packages. Preview the bundled sample without inference:

```sh
python3 examples/run_metatool.py --dry-run
```

With an [Ollama-compatible server](https://docs.ollama.com/api/openai-compatibility) running, for example:

```sh
ollama pull qwen2.5:7b
ollama pull qwen3.5:4b
python3 examples/run_metatool.py --model qwen2.5:7b --limit 3 --taus 0.95 0.9 0.8 --output results/smoke.json
```

Reconstruction uses `--model`; the default judge is **Qwen3.5-4B** (`qwen3.5:4b`). Override it with `--judge-model`. `--base-url` defaults to `http://localhost:11434/v1`; `--judge-base-url` can target a separate server. `VGC_MODEL`, `VGC_BASE_URL`, and `VGC_JUDGE_MODEL` provide environment defaults. The runner prints and records both model names.

Optional authentication uses `VGC_API_KEY` and `VGC_JUDGE_API_KEY`. The judge inherits the reconstruction key only when both configured endpoint URLs match after removing trailing slashes. HTTP redirects are rejected, and credentials are omitted from request records.

The judge defaults to `--judge-reasoning-effort none`, requesting disabled thinking through Ollama's compatibility API. Use `default` to omit the field for a server that does not support it. Reconstruction does not send a reasoning-effort override. `--max-tokens` and `--timeout` apply to both clients.

The bundled sample has 25 unmodified descriptions from a pinned [MetaTool catalog](https://github.com/HowieHwong/MetaTool/blob/35e81bb7576826e980c80fed8f8c0a2b4a1e6fbb/dataset/plugin_des.json). `data/metatool/provenance.json` records source revision, hashes, and sampling; the upstream license is included. `load_metatool(path, limit=25, seed=0)` validates the catalog and samples sorted names reproducibly. `limit=None` loads all tools through the Python API. Use `--data` for another native catalog. Queries and accuracy labels are not loaded.

The additions are:

- `LocalChatClient`: stateless text requests, with raw prompts, replies, completion status, and server-reported usage retained for inspection. Failed, malformed, truncated, and empty responses stop the run.
- `LocalToolCaller`: existing closed-book prompts using the atomizer's marker, plus strict JSON validation for structured reconstructions. Its separate `call()` method checks the tool name and arguments-object shape; it does not validate parameter values, perform multi-tool selection, or execute calls.
- `ExactJudge`: JSON-aware literal equality and unordered enum membership.
- `CoverageJudge`: optional-property field/value coverage, excluding visible `type` and penalizing missing, incorrect, and extra fields.
- `SemanticJudge`: model-based text fidelity scoring, with finite-score validation and recorded explanations. Exact matches skip judge inference. `FidelityJudge` dispatches by atom kind.
- A runner-local all-atoms compressor and in-memory schema cache, used with the existing pipeline.

Reports include originals, compressed schemas, per-atom scores, reconstructions, explanations, request traces, settings, and input/source hashes. The output destination is checked before inference and atomically replaced after each tool. Failures save partial results when possible and exit nonzero. Existing reports require `--overwrite` or a new path. These artifacts are not resumable runs or persistent score caches. `results/` is ignored by Git.

Token totals remain unknown when any request omits that field; `reported_*` fields retain available subtotals. Inference usage measures reconstruction and judging costs, while schema savings remain character counts. Record server versions and exact model digests separately for reproducibility.

The local-client and runner checks are in `tests/test_local.py`, `tests/test_judges.py`, and `tests/test_metatool.py`. Run them with `python3 -W error -m unittest tests.test_local tests.test_judges tests.test_metatool`.

Separate generator/judge models do not establish judge reliability. Explanations can contain factual mistakes; human calibration and downstream tool-selection evaluation are still needed before treating these scores as evidence of safe deletion.

## Demos

- `py examples/demo_atomizer.py` prints a schema and several versions with atoms deleted, as the compressed schema would be.
- `py examples/demo_mask.py` shows `mask` and `delete` side by side for each kind of atom.
- `py examples/demo_prompt.py` prints the closed-book regeneration prompt for a few atoms and parses a sample reply.
- `py examples/demo_stats.py` prints the statistics report on synthetic scores.
- `py examples/demo_pipeline.py` runs the real `Pipeline` with a toy model and judge and prints which atoms are deleted at each `τ`.

## Tests

Tests are in `tests/`: `py -m unittest discover -s tests -t .`

## Open issues

Limitations of the current design.

- **The independent rule gives no joint guarantee.** Atoms are scored one at a time, so two atoms that are each recoverable only from the other can both be deleted. The accuracy curve over the `τ` sweep is what reveals this. If two such atoms tie on score, a finer `τ` grid cannot separate them.
- **One child is always kept when a parent fails.** When every child passes but the parent does not, the weakest child stays, even where deleting all of them would have been harmless. For an optional property this keeps one piece of its content, such as the description, unless the property as a whole passes.
- **Scores are specific to the model, judge and masked prompt they were computed with.** They do not transfer to another model without re-scoring.
- **Savings are measured in characters, not model tokens,** until real LLM calls report token usage.
- **The sentence splitter is rule-based.** It under-splits on endings such as `°F.` and a trailing `etc.`, so one atom can hold two claims.
- **The optional-property atom is coarse.** Deleting it keeps the key and type but drops everything else, including nested structure.
- **MetaTool has only descriptions,** so only description atoms exist for it.
- **The joint beam is auxiliary and off.** With `use_beam=True` the compression curve plateaus until `τ` falls below the joint score of dependent atoms.

## To do

- Concrete `ToolCaller` for a real LLM, the exact, coverage and semantic judges, a `Compressor`, and a `SchemaCache`.
- Evaluation harness: load MetaTool, BFCL and RoTBench, and measure tool-selection accuracy and token savings along the `τ` sweep.
- Atomize `examples` and constraints such as `maxLength` and `minimum` for schemas that have them.
- Support MCP and Anthropic schema keys (`inputSchema`, `input_schema`).
- Coarse-to-fine scoring to cut model calls.
- Use `closed_book_prompt` and `parse_regeneration` in a concrete `ToolCaller`.
- Compute per-kind accuracy once the evaluation harness exists.
- Compute tool-name peakedness (needed for RQ3, not available yet) and join it with `tool_table`.
- Compare marker styles (`[MASK:kind]`, `[MASK]`, `___`, `<missing>`) on regeneration fidelity with the target models.
- Take token counts from the LLM API's usage data when real calls are made, and use them in place of the character count for savings.
- Compare the sentence splitter with pySBD.
- Read the peakedness, model and dataset entries from the config.
- For the joint beam: a relaxed joint threshold or group-wise handling of dependent atoms.

