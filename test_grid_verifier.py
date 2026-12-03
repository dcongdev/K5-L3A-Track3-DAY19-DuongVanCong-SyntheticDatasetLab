import unittest

from grid_tasks import GridTask, generate_task
from grid_verifier import Verdict, verify


class GridVerifierTest(unittest.TestCase):
    def test_correct_paths(self):
        task = GridTask("test-grid", 0, ("S..", ".#.", "..G"))
        for output in ('{"moves":"RRDD"}', '  {"moves":"DDRR"}\n'):
            with self.subTest(output=output):
                self.assertEqual(verify(task, output), Verdict("PASS", "shortest_path"))

    def test_rejected_outputs(self):
        task = GridTask("test-grid", 0, ("S..", ".#.", "..G"))
        cases = (
            ('{"moves":"RLRRDD"}', Verdict("FAIL", "not_shortest")),
            ('{"moves":"RDRD"}', Verdict("FAIL", "hit_wall", 2)),
            ('{"moves":"URRDD"}', Verdict("FAIL", "out_of_bounds", 1)),
            ('{"moves":"RRXD"}', Verdict("FAIL", "invalid_move", 3)),
            ('{"moves":"RRD"}', Verdict("FAIL", "goal_not_reached")),
            ('{"moves":"RRD","steps":4}', Verdict("FAIL", "invalid_schema")),
            ('{"moves":"RRD"} {"moves":"RRDD"}', Verdict("FAIL", "invalid_json")),
            ('{"moves":"RRD","moves":"RRDD"}', Verdict("FAIL", "invalid_json")),
            ('{"moves":["R","R","D","D"]}', Verdict("FAIL", "invalid_schema")),
            ('[["moves","RRDD"]]', Verdict("FAIL", "invalid_schema")),
            ('```json\n{"moves":"RRDD"}\n```', Verdict("FAIL", "invalid_json")),
        )
        for output, expected in cases:
            with self.subTest(output=output):
                self.assertEqual(verify(task, output), expected)

    def test_generated_task(self):
        task = generate_task(19)
        self.assertEqual(verify(task, '{"moves":"RRRRDDDD"}'), Verdict("PASS", "shortest_path"))

    def test_shortest_path_can_require_a_detour(self):
        task = GridTask("test-detour", 0, ("S....", "####.", ".....", ".####", "....G"))
        output = '{"moves":"RRRRDDLLLLDDRRRR"}'
        self.assertEqual(verify(task, output), Verdict("PASS", "shortest_path"))


if __name__ == "__main__":
    unittest.main()
