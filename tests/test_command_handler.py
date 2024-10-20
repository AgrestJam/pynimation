import unittest
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from unittest.mock import patch
from io import StringIO
from command_handler import handle_command, variables, handle_play

class TestCommandHandler(unittest.TestCase):
    # ... [previous test methods remain unchanged] ...

    @patch('command_handler.play_frames')
    def test_handle_play_with_zero_args(self, mock_play_frames):
        handle_command("play")
        mock_play_frames.assert_called_once()

    @patch('command_handler.play_frames')
    def test_handle_play_with_one_arg(self, mock_play_frames):
        handle_command("play 3")
        self.assertEqual(mock_play_frames.call_count, 3)

    @patch('sys.stdout', new_callable=StringIO)
    def test_handle_play_with_invalid_args(self, mock_stdout):
        handle_command("play 3 4")
        self.assertIn("Invalid number of arguments", mock_stdout.getvalue())

if __name__ == '__main__':
    unittest.main()
