import unittest
from unittest.mock import patch

from ai_logic import classify_transactions_batch


class TransactionClassificationTests(unittest.TestCase):
    def test_rule_matches_do_not_load_the_ai_model(self):
        with patch("ai_logic.load_micromodel") as load_model:
            categories = classify_transactions_batch(["NTUC FairPrice", "Grab"])

        self.assertEqual(categories, ["Groceries", "Transport"])
        load_model.assert_not_called()

    def test_travel_merchants_use_the_travel_category_without_loading_the_model(self):
        with patch("ai_logic.load_micromodel") as load_model:
            categories = classify_transactions_batch(
                ["Singapore Airlines", "Agoda booking"]
            )

        self.assertEqual(categories, ["Travel", "Travel"])
        load_model.assert_not_called()

    def test_model_load_failure_falls_back_to_others_for_unmatched_merchants(self):
        with patch(
            "ai_logic.load_micromodel", side_effect=RuntimeError("model unavailable")
        ), self.assertLogs("ai_logic", level="ERROR"):
            categories = classify_transactions_batch(["NTUC FairPrice", "Unknown shop"])

        self.assertEqual(categories, ["Groceries", "Others"])

    def test_model_is_loaded_once_for_unmatched_transactions(self):
        with patch("ai_logic.load_micromodel", return_value=("tokenizer", "model")) as load_model, \
             patch("ai_logic.classify_with_ai", side_effect=["Shopping", "Bills"]) as classify:
            categories = classify_transactions_batch(["Unknown shop", "Unknown bill"])

        self.assertEqual(categories, ["Shopping", "Bills"])
        load_model.assert_called_once_with()
        self.assertEqual(classify.call_count, 2)

    def test_inference_failure_falls_back_to_others(self):
        with patch("ai_logic.load_micromodel", return_value=("tokenizer", "model")), \
             patch("ai_logic.classify_with_ai", side_effect=RuntimeError("inference failed")), \
             self.assertLogs("ai_logic", level="ERROR"):
            categories = classify_transactions_batch(["Unknown shop"])

        self.assertEqual(categories, ["Others"])


if __name__ == "__main__":
    unittest.main()
