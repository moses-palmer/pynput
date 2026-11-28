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

import importlib
import sys
import types
import unittest
from unittest import mock


def _make_fake_xlib(displays_created):
    xlib_mod = types.ModuleType('Xlib')
    display_mod = types.ModuleType('Xlib.display')
    keysymdef_mod = types.ModuleType('Xlib.keysymdef')
    threaded_mod = types.ModuleType('Xlib.threaded')
    xk_mod = types.ModuleType('Xlib.XK')
    protocol_mod = types.ModuleType('Xlib.protocol')
    rq_mod = types.ModuleType('Xlib.protocol.rq')

    keysymdef_mod.__all__ = []
    xk_mod.NoSymbol = 0
    xk_mod.XK_A = 65
    xk_mod.XK_Z = 90
    xk_mod.XK_a = 97
    xk_mod.XK_z = 122
    xk_mod.load_keysym_group = lambda group: None

    class FakeEventField(object):
        def __init__(self, _):
            pass

    rq_mod.EventField = FakeEventField
    protocol_mod.rq = rq_mod

    class FakeDisplay(object):
        def __init__(self):
            self.closed = False
            displays_created.append(self)

        def close(self):
            self.closed = True

        def set_error_handler(self, handler):
            return None

        def sync(self):
            return None

        def has_extension(self, name):
            return False

        def __getattr__(self, attr):
            raise AttributeError(attr)

    display_mod.Display = FakeDisplay
    xlib_mod.display = display_mod
    xlib_mod.keysymdef = keysymdef_mod
    xlib_mod.threaded = threaded_mod
    xlib_mod.XK = xk_mod
    xlib_mod.protocol = protocol_mod

    return {
        'Xlib': xlib_mod,
        'Xlib.display': display_mod,
        'Xlib.keysymdef': keysymdef_mod,
        'Xlib.threaded': threaded_mod,
        'Xlib.XK': xk_mod,
        'Xlib.protocol': protocol_mod,
        'Xlib.protocol.rq': rq_mod,
    }


class XorgMissingRecordExtensionTest(unittest.TestCase):
    def test_missing_record_extension_raises_x11_error_and_cleans_up(self):
        displays_created = []
        fake_modules = _make_fake_xlib(displays_created)
        with mock.patch.dict(sys.modules, fake_modules):
            sys.modules.pop('pynput._util.xorg', None)
            from pynput._util import AbstractListener

            xorg = importlib.import_module('pynput._util.xorg')

            class DummyListener(xorg.ListenerMixin, AbstractListener):
                _EVENTS = (2, 3)

                def _handle_message(self, display, event, injected):
                    pass

            listener = DummyListener()
            listener.start()
            with listener._condition:
                ready = listener._condition.wait_for(
                    lambda: listener._ready, timeout=1.0
                )
            self.assertTrue(
                ready, 'Listener deadlocked waiting to become ready'
            )

            with self.assertRaises(xorg.X11Error):
                listener.join(timeout=1.0)

            listener.stop()
            # Initial check creates 1 display; _run creates 2 displays.
            self.assertEqual(len(displays_created), 3)
            self.assertTrue(all(d.closed for d in displays_created))

    def test_missing_record_extension_in_context_manager(self):
        displays_created = []
        fake_modules = _make_fake_xlib(displays_created)
        with mock.patch.dict(sys.modules, fake_modules):
            sys.modules.pop('pynput._util.xorg', None)
            from pynput._util import AbstractListener

            xorg = importlib.import_module('pynput._util.xorg')

            class DummyListener(xorg.ListenerMixin, AbstractListener):
                _EVENTS = (2, 3)

                def _handle_message(self, display, event, injected):
                    pass

            with self.assertRaises(xorg.X11Error):
                with DummyListener() as listener:
                    listener.join(timeout=1.0)

            self.assertEqual(len(displays_created), 3)
            self.assertTrue(all(d.closed for d in displays_created))
