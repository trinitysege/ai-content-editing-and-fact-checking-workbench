import unittest
import tempfile
from pathlib import Path
import pandas as pd
from editor import apply_safe_edits, analyze_text, compare_texts, load_samples

class EditingTests(unittest.TestCase):
    def test_safe_edits_fix_known_typography_and_common_typos(self):
        self.assertEqual(apply_safe_edits("teh team recieved it , and i use it alot"),
                         "the team recieved it, and I use it a lot.")

    def test_word_count(self):
        self.assertEqual(analyze_text("One short sentence.")["word_count"], 3)

    def test_claim_detection_flags_percentages(self):
        result = compare_texts("A draft.", "It improves results by 40 percent.")
        self.assertGreaterEqual(result["claim_count"], 1)
        self.assertTrue(result["flags"])

    def test_duplicate_sample_ids_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "samples.csv"
            pd.DataFrame([
                {"sample_id":"x","editorial_brief":"a","source_text":"a"},
                {"sample_id":"x","editorial_brief":"b","source_text":"b"}
            ]).to_csv(p,index=False)
            with self.assertRaises(ValueError):
                load_samples(p)

if __name__ == "__main__":
    unittest.main()
