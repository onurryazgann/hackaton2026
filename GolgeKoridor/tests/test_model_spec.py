import json
import tempfile
import unittest
from pathlib import Path

from golgekoridor.model_spec import FILES, LABELS, WEIGHTS_SIZE, verify_model_dir


class ModelSpecTests(unittest.TestCase):
    def test_missing_model_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaisesRegex(ValueError, "Missing model files"):
                verify_model_dir(Path(tmp))

    def test_wrong_weight_size_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)
            for name in FILES:
                (path / name).write_bytes(b"x")
            with self.assertRaisesRegex(ValueError, "Wrong model weight size"):
                verify_model_dir(path)

    def test_label_contract_is_unique(self):
        self.assertEqual(len(LABELS), 9)
        self.assertEqual(len(set(LABELS)), 9)
        self.assertEqual(LABELS[5], "Tree")
        self.assertGreater(WEIGHTS_SIZE, 14_000_000)


if __name__ == "__main__":
    unittest.main()
