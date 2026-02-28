import unittest
import json
import os
from mistralmario.utils.assets import load_levels


class TestLevels(unittest.TestCase):
    def test_load_levels(self):
        levels = load_levels()
        self.assertGreater(len(levels), 0)

    def test_level_schema(self):
        level_dir = os.path.join(os.path.dirname(__file__), "../assets/levels")
        for filename in os.listdir(level_dir):
            if filename.endswith(".json"):
                with open(os.path.join(level_dir, filename), "r") as f:
                    level = json.load(f)
                    self.assertIn("name", level)
                    self.assertIn("width", level)
                    self.assertIn("height", level)
                    self.assertIn("tiles", level)
                    self.assertIn("entities", level)
                    self.assertEqual(len(level["tiles"]), level["height"])
                    self.assertEqual(len(level["tiles"][0]), level["width"])

    def test_teleport_mapping(self):
        levels = load_levels()
        teleport_targets = set()

        for level in levels:
            for teleport in level.get("teleports", []):
                target = (
                    teleport["to"]["level"],
                    teleport["to"]["x"],
                    teleport["to"]["y"],
                )
                teleport_targets.add(target)

        for level in levels:
            for teleport in level.get("teleports", []):
                target = (
                    teleport["to"]["level"],
                    teleport["to"]["x"],
                    teleport["to"]["y"],
                )
                self.assertIn(target, teleport_targets)


if __name__ == "__main__":
    unittest.main()
