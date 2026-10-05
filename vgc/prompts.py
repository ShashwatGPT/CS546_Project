"""The closed-book regeneration prompt: given a schema with pieces masked out, ask an LLM to rebuild one of them."""
from __future__ import annotations

import json
import re
from typing import Any

from .config import HYPERPARAMETERS
from .core import Atom
from .schema import Schema

# What each kind of atom is, and the shape its reply takes: text, json_list, json_value or json_object.
KINDS = {
    "description": ("the full description of the tool", "text"),
    "description_sentence": ("one sentence of the tool's description", "text"),
    "param_description": ("the full description of a parameter", "text"),
    "param_description_sentence": ("one sentence of a parameter's description", "text"),
    "enum": ("the list of values a parameter is allowed to take", "json_list"),
    "enum_value": ("one value a parameter is allowed to take", "json_value"),
    "default": ("a parameter's default value", "json_value"),
    "optional_property": (
        "the content of an optional parameter: its description, allowed values, default and any nested fields "
        "(its name and type are shown)", "json_object"),
}

REPLY = {
    "text": "Reply with the text only, as plain text.",
    "json_list": 'Reply with a JSON list, for example ["a", "b"].',
    "json_value": 'Reply with a single JSON value, for example "a", 3 or true.',
    "json_object": 'Reply with a JSON object holding the fields the parameter would have, for example '
                   '{"description": "...", "enum": ["a", "b"], "default": "a"}. Leave out fields you cannot infer.',
}

PROMPT = """\
A tool definition has had pieces removed. Each removed piece is replaced by a marker such as {marker}.

Rebuild one removed piece from the rest of the definition and your general knowledge. You cannot call tools, browse, \
or look anything up; the definition below is all you have.

Tool definition (JSON):
{schema}

Rebuild the piece at {location}: {what}. It is shown as {marker}.
If some words appear before the marker, they are the beginning of the piece; reply with the complete piece, \
including those words. Ignore any other marker.

{reply}
Do not explain, add commentary, or use markdown fences."""


def location(atom: Atom) -> str:
    """A readable address for the atom: `parameters.properties.visibility.enum[1]` or `description (sentence 2)`."""
    path, suffix = atom.path, ""
    if atom.kind.endswith("_sentence"):
        path, suffix = path[:-1], f" (sentence {atom.path[-1] + 1})"
    out = ""
    for step in path:
        out += f"[{step}]" if isinstance(step, int) else (f".{step}" if out else str(step))
    return f"`{out}`{suffix}"


def marker_for(atom: Atom, with_kind: bool = HYPERPARAMETERS.mask_with_kind) -> str:
    """The marker text the atomizer leaves for this atom under the default config."""
    return HYPERPARAMETERS.mask_kind_marker.format(kind=atom.kind) if with_kind else HYPERPARAMETERS.mask_marker


def closed_book_prompt(masked: Schema, atom: Atom, marker: str | None = None) -> str:
    """The prompt that asks a model to rebuild `atom` from `masked`, the schema `ToolSchemaAtomizer.mask` produced.

    `marker` is the text the atomizer left where the atom was; it defaults to the config's marker for the atom's kind.
    """
    what, reply = KINDS[atom.kind]
    return PROMPT.format(
        marker=marker or marker_for(atom),
        schema=json.dumps(masked.to_dict(), indent=2, ensure_ascii=False),
        location=location(atom),
        what=what,
        reply=REPLY[reply],
    )


def parse_regeneration(reply: str, atom: Atom) -> Any:
    """Turn the model's reply into the value the judge compares: a string, a list, a JSON value or a dict.

    A reply that should be JSON but is not comes back as the stripped text, which the judge then scores low.
    """
    text = re.sub(r"^```[a-zA-Z]*\s*|\s*```$", "", reply.strip()).strip()
    if KINDS[atom.kind][1] == "text":
        return text.strip("\"'") if len(text) > 1 and text[0] == text[-1] and text[0] in "\"'" else text
    try:
        return json.loads(text)
    except ValueError:
        return text
