import unittest
import sys
import os

from unittest.mock import patch, MagicMock
from PIL import Image

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from image_processing import print_image, play_frames

class TestImageProcessing(unittest.TestCase):
    @patch('sys.stdout.write')
    def test_print_image(self, mock_write):
        # Create a mock image
        mock_image = MagicMock(spec=Image.Image)
        mock_image.size = (2, 2)
        mock_image.getpixel.side_effect = [(255, 0, 0, 255), (0, 255, 0, 255), (0, 0, 255, 255), (255, 255, 255, 0)]
        mock_image.convert.return_value = mock_image

        print_image(mock_image)

        # Check that sys.stdout.write was called
        mock_write.assert_called()

    @patch('image_processing.print_image')
    @patch('image_processing.print_timebar')
    @patch('image_processing.time.sleep')
    @patch('image_processing.get_frames')
    def test_play_frames(self, mock_get_frames, mock_sleep, mock_print_timebar, mock_print_image):
        # Mock the frames to come from ./defaults/ folder instead of ./frames/
        mock_get_frames.return_value = [
            '../defaults/frame1.png',
            '../defaults/frame2.png',
            '../defaults/frame3.png'
        ]

        play_frames(interval=100)

        # Check that print_image was called for each frame
        self.assertEqual(mock_print_image.call_count, 3)
        # Check that print_timebar was called for each frame
        self.assertEqual(mock_print_timebar.call_count, 3)
        # Check that sleep was called between frames
        self.assertEqual(mock_sleep.call_count, 3)

if __name__ == '__main__':
    unittest.main()
