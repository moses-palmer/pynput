import os
import unittest
from unittest.mock import patch

from pynput._util import backend


class BackendTest(unittest.TestCase):
    def test_uinput_defaults_to_dummy_mouse(self):
        with patch.dict(os.environ, PYNPUT_BACKEND='uinput'):
            os.environ.pop('PYNPUT_BACKEND_MOUSE', None)
            self.assertEqual(
                backend('pynput.mouse').__name__, 'pynput.mouse._dummy')

    def test_explicit_mouse_backend_takes_precedence(self):
        with patch.dict(os.environ, PYNPUT_BACKEND='uinput',
                        PYNPUT_BACKEND_MOUSE='missing'):
            with self.assertRaises(ImportError):
                backend('pynput.mouse')
