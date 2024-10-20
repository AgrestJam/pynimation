import unittest
import os
import json
import sys

# Add the parent directory to the Python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# Import the utils module
from utils import get_message, load_variables, save_variables, variables, defaults, get_rgb_color, block_char, variables_file

class TestUtils(unittest.TestCase):
    def setUp(self):
        # This method is called before each test
        self.test_variables_file = "test_variables.json"
        self.original_variables_file = variables_file
        self.original_variables = variables.copy()

    def tearDown(self):
        # This method is called after each test
        global variables_file
        variables_file = self.original_variables_file
        variables.clear()
        variables.update(self.original_variables)
        if os.path.exists(self.test_variables_file):
            os.remove(self.test_variables_file)

    def test_get_message(self):
        self.assertEqual(get_message('test_key', fallback="Test {key}"), "Test test_key")

    def test_load_save_variables(self):
        global variables_file
        variables_file = self.test_variables_file

        # Test saving variables
        test_vars = {"width": 100, "height": 100}
        variables.clear()
        variables.update(test_vars)
        save_variables()

        # Reset variables to default
        variables.clear()
        variables.update(defaults)

        # Test loading variables
        load_variables()
        self.assertEqual(variables["width"], 100)
        self.assertEqual(variables["height"], 100)

    def test_get_rgb_color(self):
        expected = f"\033[48;2;255;0;0m\033[38;2;255;0;0m{block_char}"
        self.assertEqual(get_rgb_color(255, 0, 0), expected)

if __name__ == '__main__':
    unittest.main()