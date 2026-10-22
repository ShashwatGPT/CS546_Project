"""Every tunable value in one place. Change a default here; override per run with `dataclasses.replace(HYPERPARAMETERS, ...)`."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Tuple


def tau_grid(start: float = 1.0, stop: float = 0.0, step: float = 0.05) -> Tuple[float, ...]:
    """tau values from `start` to `stop` in steps of `step`.

    Sweep slowly first (from conservative to aggressive), find where accuracy starts to fall, then call this again over
    just that range with a smaller step. Scores are computed once, so extra grid points cost no model calls.
    """
    if step <= 0:
        raise ValueError("step must be positive")
    n = round(abs(start - stop) / step)
    sign = 1 if stop >= start else -1
    return tuple(round(start + sign * i * step, 10) for i in range(n + 1))


@dataclass(frozen=True)
class Hyperparameters:
    # --- Gate and search (vgc/pipeline.py) ---
    # tau is not a fixed setting: it is swept at test time, and `Pipeline.run_pipeline(..., taus)` takes the sweep as an argument.
    # Lower tau deletes more. The default grid starts at 1.0 and steps down slowly; refine it with `tau_grid(start, stop, step)`.
    # The step is a placeholder, not from the paper.
    tau_sweep: Tuple[float, ...] = tau_grid(1.0, 0.0, 0.05)
    # Selection rule. Off (default): the paper's independent rule, an atom is deleted when its own score >= tau, so the
    # sweep deletes atoms one by one as tau falls. On: also require the whole deletion set to pass a joint check, found by
    # a beam search. That guards against atoms that are each recoverable only from the other, but the compression curve
    # then plateaus until tau falls below the joint score. Auxiliary and off for now.
    use_beam: bool = False
    beam_width: int = 4              # deletion candidates kept at each beam step; used only when use_beam is on
    max_workers: int | None = None   # threads for the tau sweep; None lets ThreadPoolExecutor decide

    # --- Atomization (vgc/tool_atomizer.py) ---
    # Words whose trailing "." does not end a sentence. Single initials ("J.", "U.S.") are handled separately.
    sentence_abbreviations: Tuple[str, ...] = ("e.g", "i.e", "etc", "vs", "approx", "dr", "mr", "mrs", "ms", "no", "fig")
    # Closed-book regeneration shows the model the schema with the atom masked. A text atom (a description or a
    # sentence) keeps this share of its words, at least one, ahead of the marker so the model knows what it was about.
    # Once an atom passes the tau gate it is removed wholly from the compressed schema; none of this head stays.
    keep_fraction: float = 0.15
    # Where a piece was removed the masked schema shows a marker. With mask_with_kind it also says what to fill in.
    mask_with_kind: bool = True
    mask_marker: str = "[MASK]"
    mask_kind_marker: str = "[MASK:{kind}]"  # {kind}: description_sentence, enum_value, ...

    # --- Statistics (vgc/stats.py) ---
    stats_taus: Tuple[float, ...] = (0.95, 0.9, 0.8, 0.5)  # taus for the per-component pass rates and per-tool savings

    # --- Local inference and the first MetaTool experiment ---
    local_base_url: str = "http://localhost:11434/v1"
    local_temperature: float = 0.0
    local_max_tokens: int = 2048
    local_timeout: float = 180.0
    local_judge_model: str = "qwen3.5:4b"
    local_judge_reasoning_effort: str = "none"  # direct JSON scoring; use "default" for server-default thinking
    metatool_sample_size: int = 25
    metatool_sample_seed: int = 0

    # --- Peakedness of the tool name (paper, Appendix A; Lee et al. 2026 values, unchanged) ---
    peakedness_samples: int = 32     # N: repeated generations
    peakedness_temperature: float = 0.4  # t
    peakedness_epsilon: float = 0.2  # epsilon

    # --- Evaluation (paper, Section 5) ---
    models: Tuple[str, ...] = ("Qwen2.5-7B", "Llama-3.1-8B", "GPT-4.1-mini")
    datasets: Tuple[str, ...] = ("MetaTool", "BFCL", "RoTBench")

    def __post_init__(self):
        if self.beam_width < 1:
            raise ValueError("beam_width must be at least 1")
        if not 0 < self.keep_fraction < 1:
            raise ValueError("keep_fraction must be between 0 and 1, exclusive")
        if any(not 0 <= tau <= 1 for tau in self.tau_sweep):
            raise ValueError("every tau must be between 0 and 1")


HYPERPARAMETERS = Hyperparameters()
