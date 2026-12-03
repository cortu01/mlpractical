import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np
import torch
from torch import nn

from arg_extractor import get_args
from data_providers import EMNISTDataProvider
from experiment_builder import ExperimentBuilder


class ComputeCompatibilityTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.experiment_dir = Path(directory.name) / "experiment"

    def build_experiment(self, use_gpu=False, continue_from_epoch=-1):
        batches = [(torch.zeros(2, 1), torch.tensor([0, 1]))]
        return ExperimentBuilder(
            network_model=nn.Linear(1, 2, bias=False),
            experiment_name=self.experiment_dir,
            num_epochs=1,
            train_data=batches,
            val_data=batches,
            test_data=batches,
            weight_decay_coefficient=0.0,
            use_gpu=use_gpu,
            continue_from_epoch=continue_from_epoch,
        )

    def test_emnist_reshapes_images_and_flat_inputs(self):
        data = {"inputs": np.zeros((2, 784), dtype=np.uint8), "targets": np.arange(2)}
        with patch("data_providers.os.path.isfile", return_value=True), patch(
            "data_providers.np.load", return_value=data
        ):
            for flatten, shape in ((False, (2, 1, 28, 28)), (True, (2, 784))):
                with self.subTest(flatten=flatten):
                    provider = EMNISTDataProvider(batch_size=2, flatten=flatten)
                    self.assertEqual(provider.inputs.shape, shape)

    def test_explicit_cpu_mode_does_not_select_cuda(self):
        with patch.object(sys, "argv", ["tutorial", "--use_gpu", "False"]), patch(
            "torch.cuda.current_device", side_effect=AssertionError("CPU mode selected CUDA")
        ), patch("torch.cuda.is_available", return_value=True):
            _, device = get_args()
            experiment = self.build_experiment()
        self.assertEqual(device.type, "cpu")
        self.assertEqual(experiment.device.type, "cpu")

    def test_training_saves_a_plain_score_and_reloads_it_for_evaluation(self):
        with patch("torch.cuda.is_available", return_value=False):
            experiment = self.build_experiment(use_gpu=True)
        self.assertEqual(experiment.device.type, "cpu")
        _, metrics = experiment.run_experiment()
        self.assertEqual(metrics["test_acc"], [0.5])
        path = Path(experiment.experiment_saved_models) / "train_model_0"
        checkpoint = torch.load(path, map_location="cpu", weights_only=True)
        self.assertIs(type(checkpoint["best_val_model_acc"]), float)

    def test_resume_loads_a_legacy_numpy_score(self):
        experiment = self.build_experiment(continue_from_epoch=-2)
        path = Path(experiment.experiment_saved_models) / "train_model_latest"
        torch.save({
            "network": experiment.state_dict(),
            "best_val_model_acc": np.float64(0.75),
            "best_val_model_idx": 0,
            "current_epoch_idx": 0,
        }, path)
        resumed = self.build_experiment(continue_from_epoch=-2)
        self.assertEqual(resumed.best_val_model_acc, 0.75)
        self.assertIs(type(resumed.best_val_model_acc), float)

    def test_resume_reports_unreadable_checkpoints(self):
        with patch.object(ExperimentBuilder, "load_model", side_effect=RuntimeError("unreadable checkpoint")):
            with self.assertRaisesRegex(RuntimeError, "unreadable checkpoint"):
                self.build_experiment(continue_from_epoch=-2)
