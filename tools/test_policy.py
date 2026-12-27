import unittest

from policy import change


class PolicyTest(unittest.TestCase):
    def policy(self, *names, serial=4):
        return {"format": 1, "serial": serial, "withdrawn": [{"module": n, "since": "2026-01-01"} for n in names]}

    def names(self, policy):
        return [row["module"] for row in policy["withdrawn"]]

    def test_off_adds_and_on_removes(self):
        off = change(self.policy("a"), "module-off a b-2 b-2", "2026-02-02T01:02:03Z")
        self.assertEqual((["a", "b-2"], 5), (self.names(off), off["serial"]))
        self.assertEqual(["2026-01-01", "2026-02-02T01:02:03Z"], [row["since"] for row in off["withdrawn"]])
        on = change(off, "module-on a not-there", "2026-02-03")
        self.assertEqual((["b-2"], 6), (self.names(on), on["serial"]))

    def test_an_emptied_list_still_grows(self):
        self.assertEqual({"format": 1, "serial": 5, "withdrawn": []}, change(self.policy("a"), "module-on a", "x"))

    def test_other_titles_are_not_ours(self):
        for title in ("", "module-off", "module-off ", "module-off  a", "module-off A", "module-off a\n", "module-off a; rm -rf /",
                      "module-off $(id)", "module-off a b\nmodule-on c", " module-off a", "Module-off a", "module-delete a", "module-off a-"):
            self.assertIsNone(change(self.policy(), title, "x"), title)

    def test_a_broken_file_is_not_built_on(self):
        for broken in ({"format": 2, "serial": 1, "withdrawn": []}, {"format": 1, "serial": "1", "withdrawn": []},
                       {"format": 1, "serial": 1, "withdrawn": [{"module": "A b"}]}):
            with self.assertRaises(ValueError):
                change(broken, "module-off a", "x")


if __name__ == "__main__":
    unittest.main()
