"""Freeze the demonstrations of the ToolQA few-shot agent (examples/run_toolqa.py --agent react).

The questions, thoughts and call sequences are ToolQA's own easy demonstrations (benchmark/ReAct/code/fewshots.py,
TOOLQA_EASY8), rewritten as JSON calls on the schemas of examples/toolqa_tools.py. Each observation is what the offline
environment returns for the call, cut to OBS_CHARS characters. Changes from ToolQA's text: the EdgeCheck demonstration
reads AuthorNet (ToolQA's names PaperNet, where authors are not nodes), the Python demonstration assigns `ans` (what
the tool returns), and the SciRex demonstration is kept only if the retrieved text holds its answer. None of the
questions is in data_toolqa/toolqa/questions_easy.jsonl (checked here). Writes data_toolqa/toolqa/demos.json.

    TOOLQA_EMBED_DEVICE=cpu .venv-baselines/bin/python examples/toolqa_demos.py
"""
from __future__ import annotations

import json
from pathlib import Path
import sys

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from examples.toolqa_tools import Environment

DATA = Path(__file__).resolve().parent.parent / "data_toolqa/toolqa"
OBS_CHARS = 400
# (question, [(thought, tool, arguments)], final thought, answer, text the last observation must hold or None)
DEMOS = [
    ("How many extra minutes did the DL1575 flight take from ATL to MCO on 2022-01-12?",
     [("This is a question related to flights. We need to load the flights database.", "LoadDB", {"db_name": "flights"}),
      ("We need to filter the information related to the query.", "FilterDB",
       {"condition": "Flight_Number_Marketing_Airline=1575, FlightDate=2022-01-12, Origin=ATL, Dest=MCO"}),
      ("We then need to know the departure delayed time.", "GetValue", {"column_name": "DepDelay"}),
      ("We then need to know the arrival delayed time.", "GetValue", {"column_name": "ArrDelay"}),
      ("To compute the extra minutes, we need to subtract the departure delayed time from the arrival delayed time.",
       "Calculate", {"formula": "(-17)-(-7)"})],
     "After calculation, we know that the answer is -10.", "-10", "-10"),
    ("Michael had 58 golf balls. On tuesday, he lost 23 golf balls. On wednesday, he lost 2 more. How many golf balls "
     "did he have at the end of wednesday?",
     [("Maybe I can write a python program to solve this problem.", "PythonInterpreter",
       {"code": "golf_balls_initial = 58\ngolf_balls_lost_tuesday = 23\ngolf_balls_lost_wednesday = 2\n"
                "ans = golf_balls_initial - golf_balls_lost_tuesday - golf_balls_lost_wednesday"})],
     "After execution of Python Code, we know that the answer is 33.", "33", "33"),
    ("What is the corresponding Mean_IoU score of the FRRN method on Cityscapes dataset for Semantic_Segmentation task?",
     [("The question is asking some performance information about Mean_IoU score of the FRRN method on Cityscapes "
       "dataset for Semantic_Segmentation task, we need to retrieve some useful information from the scirex database.",
       "RetrieveScirex",
       {"keyword": "Mean_IoU score of the FRRN method on Cityscapes dataset for Semantic_Segmentation task"})],
     "As the approach achieves an intersection - over - union score of 71.8 % on the Cityscapes dataset, the answer "
     "should be 71.8%.", "71.8%", "71.8"),
    ("When was the paper Learning the Principle of Least Action with Reinforcement Learning. published?",
     [("The question is asking some basic information of a dblp paper. We need to load the DBLP graph.", "LoadGraph",
       {"graph_name": "dblp"}),
      ("The question is asking the published date of a paper, we need to check the node from the PaperNet in DBLP "
       "graph.", "NodeCheck",
       {"graph_name": "PaperNet", "node": "Learning the Principle of Least Action with Reinforcement Learning."})],
     "The published date of the paper is 2021.", "2021", "2021"),
    ("How many collaborators does Chao Zhang have in the DBLP graph?",
     [("The question is asking the number of collaborators of a person, we need load the DBLP graph.", "LoadGraph",
       {"graph_name": "dblp"}),
      ("The question is asking the collaborators of a person, we need to check the neighboring nodes from the "
       "AuthorNet in DBLP graph.", "NeighbourCheck", {"graph_name": "AuthorNet", "node": "Chao Zhang"})],
     "The number of collaborators of Chao Zhang is 6.", "6", "Weihong Lin"),
    ("How many papers does Chao Zhang and Weihong Lin have in common in the DBLP graph?",
     [("The question is asking the number of common papers of two persons, we need load the DBLP graph.", "LoadGraph",
       {"graph_name": "dblp"}),
      ("The question is asking the common papers of two persons, we need to check the edges between them from the "
       "AuthorNet in DBLP graph.", "EdgeCheck",
       {"graph_name": "AuthorNet", "node1": "Chao Zhang", "node2": "Weihong Lin"})],
     "The number of common papers of Chao Zhang and Weihong Lin is 1.", "1", "'weight': 1"),
    ("Where did Stephen's Opera performance take place?",
     [("The question is asking the location of Stephen's Opera performance from agenda.", "RetrieveAgenda",
       {"keyword": "Stephen's Opera performance"})],
     "The event happened in Lyric Opera House.", "Lyric Opera House", "Lyric Opera House"),
    ("What was the trading volume of coffee on 2000-01-14?",
     [("Maybe I can write a SQL query to solve this problem.", "SQLInterpreter",
       {"sql": "SELECT Volume FROM coffee.coffee_data WHERE Date = '2000-01-14';"})],
     "The volume of coffee on 2000-01-14 is 10115.", "10115", "10115"),
]


def main():
    with (DATA / "questions_easy.jsonl").open(encoding="utf-8") as stream:
        test = {json.loads(line)["question"] for line in stream if line.strip()}
    out, dropped = [], []
    for question, steps, final, answer, must in DEMOS:
        if question in test:
            raise SystemExit(f"demonstration is a test question: {question}")
        env, rendered, observation = Environment(), [], ""
        for thought, name, arguments in steps:
            observation = env.call(name, arguments)
            cut = observation if len(observation) <= OBS_CHARS else observation[:OBS_CHARS] + " ..."
            rendered.append({"thought": thought, "name": name, "arguments": arguments, "observation": cut})
        if must not in observation[:OBS_CHARS]:
            dropped.append(question)
            continue
        rendered.append({"thought": final, "name": "Finish", "arguments": {"answer": answer}})
        out.append({"question": question, "steps": rendered})
    (DATA / "demos.json").write_text(json.dumps({"observation_chars": OBS_CHARS, "dropped": dropped, "demos": out},
                                                ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{len(out)} demonstrations, dropped: {dropped}")


if __name__ == "__main__":
    main()
