"""The hyperparameter file is the single source of defaults."""
import dataclasses
import inspect
import unittest

from vgc import HYPERPARAMETERS, Hyperparameters, Pipeline, tau_grid


class HyperparametersTest(unittest.TestCase):
    def test_pipeline_default_comes_from_config(self):
        default = inspect.signature(Pipeline.__init__).parameters["beam_width"].default
        self.assertEqual(default, HYPERPARAMETERS.beam_width)

    def test_override_by_replace(self):
        wide = dataclasses.replace(HYPERPARAMETERS, beam_width=16)
        self.assertEqual(wide.beam_width, 16)
        self.assertEqual(HYPERPARAMETERS.beam_width, 4)  # the shared default is frozen

    def test_validation(self):
        with self.assertRaises(ValueError):
            Hyperparameters(beam_width=0)
        with self.assertRaises(ValueError):
            Hyperparameters(tau_sweep=(0.5, 1.5))
        for bad in (0, 1, 1.5):
            with self.assertRaises(ValueError):
                Hyperparameters(keep_fraction=bad)

    def test_beam_is_off_by_default_and_the_pipeline_follows_the_config(self):
        self.assertFalse(HYPERPARAMETERS.use_beam)
        self.assertEqual(inspect.signature(Pipeline.__init__).parameters["use_beam"].default, HYPERPARAMETERS.use_beam)

    def test_tau_grid_is_adjustable_and_refinable(self):
        self.assertEqual(tau_grid(1.0, 0.0, 0.25), (1.0, 0.75, 0.5, 0.25, 0.0))
        fine = tau_grid(0.95, 0.85, 0.01)
        self.assertEqual((fine[0], fine[-1], len(fine)), (0.95, 0.85, 11))
        self.assertEqual(tau_grid(0.0, 1.0, 0.5), (0.0, 0.5, 1.0))
        self.assertEqual(len(HYPERPARAMETERS.tau_sweep), 21)
        self.assertEqual(HYPERPARAMETERS.tau_sweep[0], 1.0)
        with self.assertRaises(ValueError):
            tau_grid(1.0, 0.0, 0)

    def test_atomizer_defaults_come_from_config(self):
        from vgc import ToolSchemaAtomizer
        atomizer = ToolSchemaAtomizer()
        self.assertEqual(atomizer.keep_fraction, HYPERPARAMETERS.keep_fraction)
        self.assertEqual(atomizer.mask_with_kind, HYPERPARAMETERS.mask_with_kind)
        self.assertEqual(atomizer.mask_marker, HYPERPARAMETERS.mask_marker)
        self.assertEqual(atomizer.mask_kind_marker, HYPERPARAMETERS.mask_kind_marker)
        self.assertTrue(0.10 <= HYPERPARAMETERS.keep_fraction <= 0.20)


if __name__ == "__main__":
    unittest.main()
