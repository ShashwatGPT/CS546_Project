from types import SimpleNamespace
import unittest

from examples import third_turn_failures as ttf

CALL = 'Thought:\nAction: get_weather\nAction Input: {"city": "Paris"}'
OTHER = 'Thought:\nAction: get_time\nAction Input: {"zone": "CET"}'
FINISH = 'Thought:\nAction: finish\nAction Input: {"answer": "It is sunny."}'


def task(gold):
    return SimpleNamespace(history=(("assistant", CALL), ("tool", '{"sky": "sun"}')), gold=[gold])


def row(reply, cf=False):
    return {"reply": reply, "cf": cf}


class ClassifyTest(unittest.TestCase):
    def test_classes(self):
        finish_task, call_task = task(FINISH), task(OTHER)
        self.assertEqual(ttf.classify(finish_task, row(FINISH, cf=True)), "correct")
        self.assertEqual(ttf.classify(finish_task, row("no action here")), "unparsed")
        self.assertEqual(ttf.classify(finish_task, row(CALL)), "repeat_call")
        self.assertEqual(ttf.classify(call_task, row(FINISH)), "stops_early")
        self.assertEqual(ttf.classify(finish_task, row(OTHER)), "keeps_going")
        repeat_tool = 'Action: get_weather\nAction Input: {"city": "Rome"}'
        self.assertEqual(ttf.classify(call_task, row(repeat_tool)), "repeat_tool")
        self.assertEqual(ttf.classify(call_task, row('Action: get_news\nAction Input: {"q": "x"}')), "wrong_tool")
        self.assertEqual(ttf.classify(call_task, row('Action: get_time\nAction Input: {"zone": "UTC"}')), "wrong_args")

    def test_gold_kind(self):
        self.assertEqual(ttf.gold_kind(task(FINISH)), "finish")
        self.assertEqual(ttf.gold_kind(task(OTHER)), "call")


class TurnRatesTest(unittest.TestCase):
    def test_base_rate_only(self):
        """Same per-task loss rate on both turns, more tasks right on turn 3: P(lost) diff 0, prediction = observed."""
        none = {}
        for i in range(10):
            none[f"rotbench_{i}"] = {"cf": i < 2}  # 2 of 10 right on turn 1
            none[f"rotbench_t3_{i}"] = {"cf": i < 6}  # 6 of 10 right on turn 3
        # each condition breaks half of the right tasks on both turns and fixes none
        broken = {"rotbench_0", "rotbench_t3_0", "rotbench_t3_1", "rotbench_t3_2"}
        cond = {i: {"cf": r["cf"] and i not in broken} for i, r in none.items()}
        r = ttf.turn_rates("m", "rotbench", [cond, cond], none, samples=200)
        self.assertAlmostEqual(r["p_lost_t1"], 0.5)
        self.assertAlmostEqual(r["p_lost_t3"], 0.5)
        self.assertAlmostEqual(r["p_lost_diff"], 0.0)
        self.assertAlmostEqual(r["predicted_t3_delta"], r["observed_t3_delta"])
        self.assertAlmostEqual(r["observed_t3_delta"], -0.3)
        self.assertLessEqual(r["p_lost_diff_lo"], 0.0)
        self.assertGreaterEqual(r["p_lost_diff_hi"], 0.0)


if __name__ == "__main__":
    unittest.main()
