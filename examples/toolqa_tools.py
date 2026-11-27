"""ToolQA (Zhuang et al., 2023, arXiv 2306.13304) for the end-to-end experiment (docs/toolqa_plan.md): its 13 tools as
JSON function schemas (TOOLS) and an offline environment that runs them (Environment).

The schemas are written from ToolQA's own tool documentation (benchmark/ReAct/code/prompts.py, fewshots.py and the tool
code); they are frozen in data_toolqa/toolqa/tools.json (examples/fetch_toolqa.py) before any scoring. The behaviour
follows ToolQA's ReAct agent (benchmark/ReAct/code/agents.py and tools/), with the same observation strings, except:

    Calculate           a local arithmetic evaluator, not WolframAlpha (which needs a paid key)
    SQLInterpreter      SQLite over the same four tables (flights.flights_data, coffee.coffee_data, airbnb.airbnb_data,
                        yelp.yelp_data), not MySQL
    RetrieveAgenda,     the embedding model ToolQA's code names (sentence-transformers/all-mpnet-base-v2), mean pooled
    RetrieveScirex      and normalised, exact top 3 by cosine similarity, not a Chroma store
    LoadDB, FilterDB,   SQLite holding each table as pandas' astype(str) gives it (examples/toolqa_prep.py), so string
    GetValue            comparisons behave as in ToolQA's pandas code
    PythonInterpreter   a subprocess with a time limit and an import allow-list; returns `ans` as ToolQA's tool does
    NeighbourCheck, ... take the graph and node names as separate arguments (ToolQA splits one string on ", ")

Files come from $TOOLQA_HOME (default /scratch/sg129/toolqa_src): corpus/external_corpus (ToolQA's download) and
cache/ (examples/toolqa_prep.py). Needs networkx, numpy, torch and transformers for the graph and retrieval tools only.
"""
from __future__ import annotations

import ast
import json
import math
import operator
import os
from pathlib import Path
import pickle
import re
import sqlite3
import statistics
import string
import subprocess
import sys
import tempfile
import threading
import time

HOME = Path(os.environ.get("TOOLQA_HOME", "/scratch/sg129/toolqa_src"))
CORPUS = HOME / "corpus/external_corpus"
CACHE = HOME / "cache"
DATABASES = ("flights", "coffee", "airbnb", "yelp")
GRAPHS = ("PaperNet", "AuthorNet")
EMBED_MODEL = "sentence-transformers/all-mpnet-base-v2"
INVALID = ("Invalid Action. Valid Actions are Calculate, RetrieveAgenda, RetrieveScirex, LoadDB, FilterDB, GetValue, "
           "LoadGraph, NeighbourCheck, NodeCheck, EdgeCheck, SQLInterpreter, PythonInterpreter and Finish.")


def _tool(name, description, properties, required):
    return {"name": name, "description": description,
            "parameters": {"type": "dict", "properties": properties, "required": required}}


TOOLS = [
    _tool("Calculate",
          "Calculate a mathematical formula and return the numeric result. Use this tool for any arithmetic on values "
          "you have already read, such as a difference between two delays or the mean of a list of numbers. It does "
          "not look anything up.",
          {"formula": {"type": "string",
                       "description": "The formula to evaluate, written with numbers, the operators + - * / and "
                                      "parentheses. The functions mean, sum, max, min, abs, round and sqrt are "
                                      "available, e.g. '(-17)-(-7)' or 'mean(247.0, 253.0, 230.0)'."}},
          ["formula"]),
    _tool("RetrieveAgenda",
          "Retrieve the agenda entries most related to a keyword query. The agenda corpus holds short descriptions of "
          "personal events: who attends, what the event is, its date, start and end time, and its location. Returns "
          "the text of the three closest entries.",
          {"keyword": {"type": "string",
                       "description": "A free-text query naming the person, the event and the date if known, e.g. "
                                      "\"Stephen's Opera performance\"."}},
          ["keyword"]),
    _tool("RetrieveScirex",
          "Retrieve the paragraphs of machine learning papers most related to a keyword query. The corpus holds "
          "sections of papers that report results, so it can answer what score a method reaches on a dataset for a "
          "task. Returns the text of the three closest paragraphs.",
          {"keyword": {"type": "string",
                       "description": "A free-text query naming the metric, method, dataset and task, e.g. 'Mean_IoU "
                                      "score of the FRRN method on Cityscapes dataset for Semantic_Segmentation "
                                      "task'."}},
          ["keyword"]),
    _tool("LoadDB",
          "Load one tabular database so that FilterDB and GetValue can read it, and return the names of its columns. "
          "Call this before FilterDB or GetValue. Loading a database replaces the one loaded before and clears every "
          "filter.",
          {"db_name": {"type": "string", "enum": list(DATABASES),
                       "description": "The database to load: flights (US flights in 2022), coffee (daily coffee "
                                      "prices), airbnb (New York listings) or yelp (businesses)."}},
          ["db_name"]),
    _tool("FilterDB",
          "Filter the loaded database by one or more conditions on its columns and return how many rows remain. The "
          "filters add up: each call narrows the rows left by the calls before it, until LoadDB is called again. "
          "Values are compared as text.",
          {"condition": {"type": "string",
                         "description": "One condition or several separated by ', '. Each condition is a column "
                                        "name, a relation (=, >, <, >= or <=) and a value, with no spaces around the "
                                        "relation and no quotes, e.g. 'Flight_Number_Marketing_Airline=1575, "
                                        "FlightDate=2022-01-12, Origin=ATL, Dest=MCO'. Column names are the ones "
                                        "LoadDB returns."}},
          ["condition"]),
    _tool("GetValue",
          "Return the value of one column in the rows of the loaded database that the filters have left. With one row "
          "left it returns that row's value; with several rows it returns their values separated by ', '.",
          {"column_name": {"type": "string",
                           "description": "The name of the column to read, exactly as LoadDB returns it, e.g. "
                                          "'DepDelay'."}},
          ["column_name"]),
    _tool("LoadGraph",
          "Load the DBLP citation data so that NeighbourCheck, NodeCheck and EdgeCheck can read it. It holds two "
          "graphs: PaperNet, whose nodes are papers, and AuthorNet, whose nodes are authors and whose edges are "
          "collaborations. Call this once before the other graph tools.",
          {"graph_name": {"type": "string", "enum": ["dblp"],
                          "description": "The graph data to load; only 'dblp' is available."}},
          ["graph_name"]),
    _tool("NeighbourCheck",
          "List the neighbours of a node in a graph. In PaperNet the neighbours of a paper are the papers linked to "
          "it by citation; in AuthorNet the neighbours of an author are the authors they have written with.",
          {"graph_name": {"type": "string", "enum": list(GRAPHS),
                          "description": "The graph to read: PaperNet or AuthorNet."},
           "node": {"type": "string",
                    "description": "The node: the full title of a paper for PaperNet, or the name of an author for "
                                   "AuthorNet, e.g. 'Chao Zhang'."}},
          ["graph_name", "node"]),
    _tool("NodeCheck",
          "Return the attributes of a node in a graph. For a paper in PaperNet these include its title, authors, "
          "year, venue, number of citations, keywords and page range; for an author in AuthorNet they include the "
          "name and organisation.",
          {"graph_name": {"type": "string", "enum": list(GRAPHS),
                          "description": "The graph to read: PaperNet or AuthorNet."},
           "node": {"type": "string",
                    "description": "The node: the full title of a paper for PaperNet, exactly as given, or the name "
                                   "of an author for AuthorNet."}},
          ["graph_name", "node"]),
    _tool("EdgeCheck",
          "Return the attributes of the edge between two nodes of a graph. In AuthorNet the edge between two authors "
          "holds the papers they wrote together and how many there are.",
          {"graph_name": {"type": "string", "enum": list(GRAPHS),
                          "description": "The graph to read: PaperNet or AuthorNet."},
           "node1": {"type": "string", "description": "The first node: a paper title or an author name."},
           "node2": {"type": "string", "description": "The second node, of the same kind as the first."}},
          ["graph_name", "node1", "node2"]),
    _tool("SQLInterpreter",
          "Run one SQL query on the tabular databases and return the rows it selects, one row per line as 'column: "
          "value' pairs. The tables are flights.flights_data, coffee.coffee_data, airbnb.airbnb_data and "
          "yelp.yelp_data, with the columns LoadDB returns. Every value is stored as text.",
          {"sql": {"type": "string",
                   "description": "The SQL query, e.g. \"SELECT Volume FROM coffee.coffee_data WHERE Date = "
                                  "'2000-01-14';\"."}},
          ["sql"]),
    _tool("PythonInterpreter",
          "Run a short piece of Python code and return the value it stores in the variable ans. Use it for "
          "calculations that take several steps. The code cannot read files or use the network.",
          {"code": {"type": "string",
                    "description": "The Python code. It must assign its result to a variable named ans, e.g. "
                                   "'total = 3 * 11\\nans = total + 5'."}},
          ["code"]),
    _tool("Finish",
          "Return the final answer to the question and end the task. Call this once, when you know the answer.",
          {"answer": {"type": "string",
                      "description": "The answer only, with no explanation and no unit unless the question asks for "
                                     "one, e.g. '21:43' or '2021'."}},
          ["answer"]),
]
NAMES = tuple(t["name"] for t in TOOLS)


# ------------------------------------------------------------------------------------------------- scoring (ToolQA's)

def normalize_answer(s: str) -> str:
    """benchmark/ReAct/code/agents.py normalize_answer."""
    text = "".join(ch for ch in s.lower() if ch not in set(string.punctuation))
    return " ".join(re.sub(r"\b(a|an|the|usd)\b", " ", text).split())


def exact_match(answer, key) -> bool:
    return normalize_answer(str(answer)) == normalize_answer(str(key))


# ------------------------------------------------------------------------------------------------- calculator

_BIN = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv,
        ast.Pow: operator.pow, ast.Mod: operator.mod, ast.FloorDiv: operator.floordiv}
_FUNCS = {"mean": lambda *a: statistics.fmean(a), "avg": lambda *a: statistics.fmean(a), "sum": lambda *a: math.fsum(a),
          "max": max, "min": min, "abs": abs, "round": round, "sqrt": math.sqrt, "log": math.log, "exp": math.exp,
          "floor": math.floor, "ceil": math.ceil, "median": lambda *a: statistics.median(a)}


def calculate(formula: str) -> str:
    def ev(node):
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)) and not isinstance(node.value, bool):
            return node.value
        if isinstance(node, ast.BinOp) and type(node.op) in _BIN:
            left, right = ev(node.left), ev(node.right)
            if isinstance(node.op, ast.Pow) and abs(right) > 64:
                raise ValueError("exponent too large")
            return _BIN[type(node.op)](left, right)
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.USub, ast.UAdd)):
            return -ev(node.operand) if isinstance(node.op, ast.USub) else ev(node.operand)
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id.lower() in _FUNCS \
                and not node.keywords:
            args = [ev(a) for a in node.args]
            if len(args) == 1 and isinstance(node.args[0], (ast.List, ast.Tuple)):
                args = args[0]
            return _FUNCS[node.func.id.lower()](*args)
        if isinstance(node, (ast.List, ast.Tuple)):
            return [ev(e) for e in node.elts]
        raise ValueError("unsupported expression")

    text = formula.strip().replace("^", "**").replace("×", "*").replace("÷", "/")
    value = ev(ast.parse(text, mode="eval").body)
    if isinstance(value, float):
        value = round(value, 6)
        if value == int(value) and abs(value) < 1e15:
            return str(int(value)) if "." not in formula and "/" not in formula else str(value)
    return str(value)


# ------------------------------------------------------------------------------------------------- python interpreter

PY_IMPORTS = {"math", "statistics", "datetime", "re", "json", "collections", "itertools", "fractions", "decimal",
              "functools", "random", "string", "time", "calendar"}
PY_BANNED = {"open", "exec", "eval", "compile", "__import__", "input", "breakpoint", "globals", "locals", "vars",
             "getattr", "setattr", "delattr", "os", "sys", "subprocess", "shutil", "socket", "pathlib"}


def run_python(code: str, timeout: float = 20.0) -> str:
    tree = ast.parse(code)
    for node in ast.walk(tree):
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            names = [a.name for a in node.names] if isinstance(node, ast.Import) else [node.module or ""]
            if any(n.split(".")[0] not in PY_IMPORTS for n in names):
                raise ValueError(f"import of {names} is not allowed")
        if isinstance(node, ast.Name) and node.id in PY_BANNED:
            raise ValueError(f"{node.id} is not allowed")
        if isinstance(node, ast.Attribute) and node.attr.startswith("__"):
            raise ValueError("dunder attributes are not allowed")
    runner = ("import sys\nglobal_var = {'ans': 0}\nexec(compile(sys.stdin.read(), 'code', 'exec'), global_var)\n"
              "print(str(global_var['ans']))")
    with tempfile.TemporaryDirectory() as folder:
        done = subprocess.run([sys.executable, "-I", "-c", runner], input=code, capture_output=True, text=True,
                              timeout=timeout, cwd=folder, env={"PATH": "/usr/bin:/bin"})
    if done.returncode != 0:
        raise RuntimeError(done.stderr.strip().splitlines()[-1] if done.stderr.strip() else "the code failed")
    return done.stdout.strip().splitlines()[-1] if done.stdout.strip() else ""


# ------------------------------------------------------------------------------------------------- shared resources

class _SafeUnpickler(pickle.Unpickler):
    """The DBLP pickles hold networkx graphs and plain dicts; nothing else may be constructed while loading them."""
    ALLOWED = ("networkx.", "builtins.", "collections.", "copyreg.")
    NUMPY = {"numpy.core.multiarray.scalar", "numpy._core.multiarray.scalar", "numpy.dtype"}
    BUILTINS = {"dict", "list", "set", "frozenset", "tuple", "str", "int", "float", "bool", "bytes", "object", "complex"}

    def find_class(self, module, name):
        full = f"{module}.{name}"
        if module == "builtins" and name not in self.BUILTINS:
            raise pickle.UnpicklingError(f"{full} is not allowed")
        if full in self.NUMPY:  # the graphs' attribute values are numpy scalars: data only
            return super().find_class(module, name)
        if not full.startswith(self.ALLOWED) or (module == "copyreg" and name != "_reconstructor"):
            raise pickle.UnpicklingError(f"{full} is not allowed")
        return super().find_class(module, name)


class Resources:
    """What every episode shares: the DBLP graphs and the retrieval corpora and embedder, loaded on first use."""

    def __init__(self):
        self.lock = threading.Lock()
        self.graph = None
        self.corpora = {}
        self.embedder = None

    def graphs(self):
        with self.lock:
            if self.graph is None:
                def load(name):
                    with (CORPUS / "dblp" / name).open("rb") as stream:
                        return _SafeUnpickler(stream).load()
                self.graph = {"PaperNet": (load("paper_net.pkl"), load("title2id_dict.pkl"), load("id2title_dict.pkl")),
                              "AuthorNet": (load("author_net.pkl"), load("author2id_dict.pkl"), load("id2author_dict.pkl"))}
            return self.graph

    def embed(self, texts, batch=64):
        import numpy as np
        import torch
        from transformers import AutoModel, AutoTokenizer
        if self.embedder is None:
            device = "cuda" if torch.cuda.is_available() and os.environ.get("TOOLQA_EMBED_DEVICE", "cuda") == "cuda" else "cpu"
            self.embedder = (AutoTokenizer.from_pretrained(EMBED_MODEL), AutoModel.from_pretrained(EMBED_MODEL).to(device).eval(), device)
        tokenizer, model, device = self.embedder
        out = []
        with torch.no_grad():
            for i in range(0, len(texts), batch):
                enc = tokenizer(texts[i:i + batch], padding=True, truncation=True, max_length=384, return_tensors="pt").to(device)
                hidden = model(**enc).last_hidden_state
                mask = enc["attention_mask"].unsqueeze(-1).to(hidden.dtype)
                pooled = (hidden * mask).sum(1) / mask.sum(1).clamp(min=1e-9)
                out.append(torch.nn.functional.normalize(pooled, dim=1).cpu().numpy())
        return np.concatenate(out).astype("float32")

    def retrieve(self, corpus, query, k=3):
        import numpy as np
        with self.lock:
            if corpus not in self.corpora:
                docs = json.loads((CACHE / f"{corpus}_docs.json").read_text(encoding="utf-8"))
                self.corpora[corpus] = (docs, np.load(CACHE / f"{corpus}_embeddings.npy"))
            docs, matrix = self.corpora[corpus]
            scores = matrix @ self.embed([query])[0]
        best = np.argsort(-scores, kind="stable")[:k]
        return "\n".join(docs[i] for i in best)


RESOURCES = Resources()


def _plain(value):
    """The graphs hold numpy scalars; numpy 2 prints them as np.int64(2021), ToolQA's observations show 2021."""
    if isinstance(value, dict):
        return {k: _plain(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_plain(v) for v in value]
    return value.item() if hasattr(value, "item") and not isinstance(value, (str, bytes)) else value
_LOCAL = threading.local()


def _db():
    """One read-only connection per thread, with every database also attached under its own name for SQL."""
    if getattr(_LOCAL, "db", None) is None:
        conn = sqlite3.connect("file::memory:", uri=True, check_same_thread=False)
        for name in DATABASES:
            if not (CACHE / f"{name}.sqlite").exists():
                raise FileNotFoundError(f"{name}.sqlite is missing; run examples/toolqa_prep.py --tables")
            conn.execute(f"ATTACH DATABASE 'file:{CACHE / (name + '.sqlite')}?mode=ro' AS {name}")
        _LOCAL.db = conn
    return _LOCAL.db


# ------------------------------------------------------------------------------------------------- environment

class Environment:
    """One episode's tool state. `call(name, arguments)` returns the observation; Finish is handled by the runner."""

    def __init__(self):
        self.db = None          # loaded database name
        self.where = []         # [(column, operator, value)] applied so far
        self.graph_loaded = False

    def call(self, name, arguments) -> str:
        if name not in NAMES:
            return INVALID
        schema = next(t for t in TOOLS if t["name"] == name)["parameters"]
        if not isinstance(arguments, dict) or any(k not in arguments for k in schema["required"]):
            return f"The arguments of {name} are missing or malformed. It needs: {', '.join(schema['required'])}."
        args = {k: v if isinstance(v, str) else json.dumps(v) if isinstance(v, (dict, list)) else str(v)
                for k, v in arguments.items()}
        return str(getattr(self, "_" + name)(args)).strip("\n").strip()

    # -- math and code
    def _Calculate(self, a):
        try:
            return calculate(a["formula"])
        except Exception:
            return "Illegal Mathematical Expression. Please try again."

    def _PythonInterpreter(self, a):
        try:
            return run_python(a["code"])
        except Exception as exc:
            return f"An error occurred: {exc}"

    def _SQLInterpreter(self, a):
        try:
            conn, deadline = _db(), time.monotonic() + 60
            conn.set_progress_handler(lambda: time.monotonic() > deadline, 100000)
            try:
                cursor = conn.execute(a["sql"])
                names = [d[0] for d in cursor.description]
                rows = cursor.fetchmany(200)
            finally:
                conn.set_progress_handler(None, 0)
            return "\n".join(", ".join(f"{n}: {v}" for n, v in zip(names, row)) for row in rows)
        except Exception:
            return "There is something wrong with the SQL command you send. Please modify it."

    # -- retrieval
    def _retrieve(self, corpus, a):
        try:
            return RESOURCES.retrieve(corpus, a["keyword"])
        except Exception:
            return "There is no information that can be matched in the database. Please try another query."

    def _RetrieveAgenda(self, a):
        return self._retrieve("agenda", a)

    def _RetrieveScirex(self, a):
        return self._retrieve("scirex", a)

    # -- tables (ToolQA's table_toolkits on SQLite text columns)
    def _columns(self):
        return [row[1] for row in _db().execute(f'PRAGMA {self.db}.table_info("{self.db}_data")')]

    def _sql(self, where, select="COUNT(*)"):
        clause = " AND ".join(f'"{c}" {op} ?' for c, op, _ in where) or "1"
        return f'SELECT {select} FROM {self.db}."{self.db}_data" WHERE {clause}', [v for _, _, v in where]

    def _LoadDB(self, a):
        if a["db_name"] not in DATABASES:
            return "The database you want to query in not in the list. Please change another database for query."
        self.db, self.where = a["db_name"], []
        return (f"We have successfully loaded the {self.db} database, including the following columns: "
                f"{', '.join(self._columns())}.")

    def _FilterDB(self, a):
        wrong = "There is something wrong with the arguments you send for filtering. Please modify it."
        if self.db is None:
            return wrong
        backup, columns = list(self.where), set(self._columns())
        for command in a["condition"].split(", "):
            op = next((o for o in (">=", "<=", ">", "<", "=") if o in command), None)
            if op is None:
                continue
            parts = command.split(op)
            column, value = parts[0], parts[1]
            if column not in columns:
                return f"we have failed when conducting the {command} command. Please make changes."
            self.where.append((column, op, value))
            if _db().execute(*self._sql(self.where)).fetchone()[0] == 0:
                self.where = backup
                return f"The filtering query {command} is incorrect. Please modify the condition."
        count = _db().execute(*self._sql(self.where)).fetchone()[0]
        return f"We have successfully filtered the data ({count} rows)."

    def _GetValue(self, a):
        missing = "The value you are querying does not exist. Please modify it."
        if self.db is None or a["column_name"] not in self._columns():
            return missing
        sql, params = self._sql(self.where, f'"{a["column_name"]}"')
        values = [row[0] for row in _db().execute(sql + " ORDER BY rowid LIMIT 2000", params)]
        return ", ".join(values) if values else missing

    # -- graphs (ToolQA's graph_toolkits)
    def _LoadGraph(self, a):
        if a["graph_name"].lower() != "dblp":
            return "The graph you want to query in not in the list. Please change another graph for query."
        RESOURCES.graphs()
        self.graph_loaded = True
        return "DBLP data is loaded, including two graphs: AuthorNet and PaperNet."

    def _graph(self, a):
        if not self.graph_loaded or a["graph_name"] not in GRAPHS:
            raise ValueError
        return RESOURCES.graphs()[a["graph_name"]]

    def _NeighbourCheck(self, a):
        try:
            graph, to_id, to_name = self._graph(a)
            return str([to_name[n] for n in graph.neighbors(to_id[a["node"]])])
        except Exception:
            return "There is something wrong with the arguments you send for neighbour checking. Please modify it."

    def _NodeCheck(self, a):
        try:
            graph, to_id, _ = self._graph(a)
            return str(_plain(graph.nodes[to_id[a["node"]]]))
        except KeyError:
            return "The node does not exist in the graph. Please modify it."
        except Exception:
            return "There is something wrong with the arguments you send for node checking. Please modify it."

    def _EdgeCheck(self, a):
        try:
            graph, to_id, _ = self._graph(a)
            edge = dict(graph.edges[to_id[a["node1"]], to_id[a["node2"]]])
            if a["graph_name"] == "AuthorNet" and "papers" in edge:
                titles = RESOURCES.graphs()["PaperNet"][2]
                edge["papers"] = [titles.get(p, p) for p in edge["papers"]]
            return str(_plain(edge))
        except KeyError:
            return "There is no edge between the two nodes. Please modify it."
        except Exception:
            return "There is something wrong with the arguments you send for edge checking. Please modify it."
