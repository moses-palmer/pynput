# coding=utf-8
# pynput
# Copyright (C) 2015-2024 Moses Palmér
#
# This program is free software: you can redistribute it and/or modify it under
# the terms of the GNU Lesser General Public License as published by the Free
# Software Foundation, either version 3 of the License, or (at your option) any
# later version.
#
# This program is distributed in the hope that it will be useful, but WITHOUT
# ANY WARRANTY; without even the implied warranty of MERCHANTABILITY or FITNESS
# FOR A PARTICULAR PURPOSE. See the GNU Lesser General Public License for more
# details.
#
# You should have received a copy of the GNU Lesser General Public License
# along with this program. If not, see <http://www.gnu.org/licenses/>.

import ctypes
import sys
import unittest


@unittest.skipUnless(sys.platform == 'win32', 'Windows-only test')
class Win32MouseScrollTest(unittest.TestCase):
    def _dispatch_scroll(self, msg, raw_delta):
        from ctypes import wintypes

        from pynput._util.win32 import SystemHook
        from pynput.mouse._win32 import Listener

        received = []
        listener = Listener(
            on_scroll=lambda x, y, dx, dy, injected: received.append(
                (x, y, dx, dy, injected)
            )
        )
        hook_data = Listener._MSLLHOOKSTRUCT(
            pt=wintypes.POINT(100, 200),
            mouseData=(raw_delta & 0xFFFF) << 16,
            flags=0,
            time=0,
            dwExtraInfo=None,
        )
        listener._handle_message(
            SystemHook.HC_ACTION, msg, ctypes.byref(hook_data)
        )
        self.assertEqual(len(received), 1)
        return received[0]

    def test_vertical_sub_detent_deltas_truncate_toward_zero(self):
        from pynput.mouse._win32 import Listener

        cases = [
            (4, 0),
            (119, 0),
            (-4, 0),
            (-16, 0),
            (-119, 0),
            (120, 1),
            (-120, -1),
            (180, 1),
            (-180, -1),
            (240, 2),
            (-240, -2),
        ]
        for raw_delta, expected_dy in cases:
            with self.subTest(raw_delta=raw_delta):
                x, y, dx, dy, injected = self._dispatch_scroll(
                    Listener.WM_MOUSEWHEEL, raw_delta
                )
                self.assertEqual(
                    (x, y, dx, dy, injected), (100, 200, 0, expected_dy, False)
                )

    def test_horizontal_sub_detent_deltas_truncate_toward_zero(self):
        from pynput.mouse._win32 import Listener

        cases = [
            (4, 0),
            (-4, 0),
            (-16, 0),
            (120, 1),
            (-120, -1),
            (-180, -1),
        ]
        for raw_delta, expected_dx in cases:
            with self.subTest(raw_delta=raw_delta):
                x, y, dx, dy, injected = self._dispatch_scroll(
                    Listener.WM_MOUSEHWHEEL, raw_delta
                )
                self.assertEqual(
                    (x, y, dx, dy, injected), (100, 200, expected_dx, 0, False)
                )
