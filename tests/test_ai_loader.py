import os
import tempfile
import unittest
from unittest.mock import MagicMock
import torch
from tests import conftest

from pyforgeai import (
    SimpleNN_Pytorch,
    save_model,
)
from src.Loaders.AI_Loader import AILoader, AIModelLoadResult


class TestAILoader(unittest.TestCase):
    def setUp(self):
        self.mock_config = MagicMock()
        self.mock_config.base_dir = tempfile.mkdtemp()
        self.mock_config.config_AI = {
            "type_training": {"Genetic": True, "Q-learning": False},
            "type_model": {"Pytorch": True, "Tensorflow": False},
            "nn": {"hidden_layers": 2, "neurons_per_layer": 10},
        }
        self.loader = AILoader(self.mock_config)

    def test_selected_training_and_model(self):
        self.assertEqual(self.loader._get_selected_training(), "Genetic")
        self.assertEqual(self.loader._get_selected_model(), "Pytorch")

        # Invalid training
        self.mock_config.config_AI["type_training"] = {"Genetic": False, "Q-learning": False}
        with self.assertRaises(ValueError):
            self.loader._get_selected_training()

        # Invalid model
        self.mock_config.config_AI["type_model"] = {"Pytorch": False, "Tensorflow": False}
        with self.assertRaises(ValueError):
            self.loader._get_selected_model()

    def test_hidden_architecture(self):
        arch = self.loader._get_hidden_architecture()
        self.assertEqual(arch, [10, 10])

    def test_load_model_result_file_not_found(self):
        # Neither best_model.pyforge nor best_model.pth exists in temporary base_dir
        result = self.loader.load_model_result()
        self.assertIsInstance(result, AIModelLoadResult)
        self.assertFalse(result.model_found)
        self.assertIsNone(result.model)
        self.assertIsNone(result.error_message)

    def test_load_model_result_success(self):
        ai_dir = os.path.join(self.mock_config.base_dir, "AI")
        os.makedirs(ai_dir, exist_ok=True)
        model_path = os.path.join(ai_dir, "best_model.pyforge")

        # Create and save a valid dummy model in PyForgeAI 2.0 .pyforge format
        dummy_model = SimpleNN_Pytorch(input_size=6, output_size=2, hidden_sizes=[10, 10])
        save_model(dummy_model, path=model_path)

        result = self.loader.load_model_result()
        self.assertTrue(result.model_found)
        self.assertIsNotNone(result.model)
        self.assertIsNone(result.error_message)

        # Switching to TensorFlow when only best_model.pyforge exists must convert weights cleanly
        self.mock_config.config_AI["type_model"] = {"Pytorch": False, "Tensorflow": True}
        tf_result = self.loader.load_model_result()
        self.assertTrue(tf_result.model_found)
        self.assertIsNotNone(tf_result.model)
        self.assertIsNone(tf_result.error_message)

    def test_load_legacy_pth_fallback(self):
        ai_dir = os.path.join(self.mock_config.base_dir, "AI")
        os.makedirs(ai_dir, exist_ok=True)
        pth_path = os.path.join(ai_dir, "best_model.pth")

        dummy_model = SimpleNN_Pytorch(input_size=6, output_size=2, hidden_sizes=[6, 6])
        sd = dict(dummy_model.state_dict())
        sd["fc1.weight"] = sd["hidden_layers.0.weight"].clone()
        sd["fc1.bias"] = sd["hidden_layers.0.bias"].clone()
        torch.save({"model_state_dict": sd}, pth_path)

        result = self.loader.load_model_result()
        self.assertTrue(result.model_found)
        self.assertIsNotNone(result.model)
        self.assertIsNone(result.error_message)
        self.assertEqual(result.model.hidden_sizes, [6, 6])


if __name__ == "__main__":
    unittest.main()
