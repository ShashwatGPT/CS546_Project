"""Tool-schema compression, judged by whether the model still makes the same tool call.

    schema = ToolSchema(json_schema)
    pipe = Pipeline(ToolSchemaAtomizer(), KindCompressor({"description_sentence"}), ExactCallJudge(), InMemoryCache())
    caller = LLMToolCaller("qwen2.5-7b", model)
    compact = pipe.compress(schema, caller)             # cached per (model, schema)
    score = pipe.evaluate(schema, caller, "book a meeting at 3pm")

Extend by subclassing Atomizer, Compressor, ToolCaller, Judge, Schema or SchemaCache.
"""
from .atomizer import Atomizer, ToolSchemaAtomizer
from .cache import InMemoryCache, SchemaCache
from .caller import LLMToolCaller, ToolCaller
from .compressor import Compressor, KindCompressor
from .core import LLM, Atom, ToolCall
from .judges import ArgumentJudge, ExactCallJudge, Judge, SchemaJudge
from .pipeline import CompressionResult, Pipeline
from .schema import Schema, ToolSchema
