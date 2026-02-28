import json
import os


class SaveSystem:
    def __init__(self):
        self.save_file = os.path.join(os.path.dirname(__file__), "../../save.json")
        self.data = self._load()

    def _load(self):
        if os.path.exists(self.save_file):
            with open(self.save_file, "r") as f:
                return json.load(f)
        return {"unlocked_levels": 1, "best_scores": {}}

    def save(self):
        with open(self.save_file, "w") as f:
            json.dump(self.data, f)

    def unlock_level(self, level):
        self.data["unlocked_levels"] = max(self.data["unlocked_levels"], level)
        self.save()

    def update_score(self, level, score):
        if (
            level not in self.data["best_scores"]
            or score > self.data["best_scores"][level]
        ):
            self.data["best_scores"][level] = score
            self.save()
