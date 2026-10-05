"""Checks for the abstract interface skeleton."""
import unittest

from vgc import Atomizer, Compressor, Judge, Pipeline, Schema, SchemaCache, ToolCaller


class AbstractInterfaceTest(unittest.TestCase):
    def test_interfaces_cannot_be_instantiated(self):
        for interface in (Schema, Atomizer, Compressor, ToolCaller, Judge, SchemaCache, Pipeline):
            with self.subTest(interface=interface.__name__), self.assertRaises(TypeError):
                interface()


if __name__ == "__main__":
    unittest.main()
