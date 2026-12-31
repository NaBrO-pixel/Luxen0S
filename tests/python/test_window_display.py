"""Title bar minimize (dock side) and luxenos-display-fit."""
import importlib.machinery
import importlib.util
import os
import sys
import tempfile
import unittest
from unittest import mock

import helpers

from luxenos import dock, swayipc

sys.dont_write_bytecode = True
_path = os.path.join(helpers.CHROOT, "usr", "local", "bin", "luxenos-display-fit")
_loader = importlib.machinery.SourceFileLoader("display_fit", _path)
display_fit = importlib.util.module_from_spec(importlib.util.spec_from_loader("display_fit", _loader))
_loader.exec_module(display_fit)


def tree(ws, tiled=(), floating=()):
    def win(i, kind):
        return {"id": i, "type": kind, "pid": 1, "app_id": "foot", "nodes": [], "floating_nodes": []}
    return {"type": "root", "nodes": [{"type": "output", "name": "o", "nodes": [{
        "type": "workspace", "name": ws,
        "nodes": [win(i, "con") for i in tiled],
        "floating_nodes": [win(i, "floating_con") for i in floating]}]}]}


class RememberFloating(unittest.TestCase):
    def test_minimized_window_keeps_its_last_state(self):
        state = {}
        dock.remember_floating(state, tree("1", tiled=[1], floating=[2]))
        self.assertEqual(state, {1: False, 2: True})
        # everything in the scratchpad floats: that must not be recorded
        dock.remember_floating(state, tree(dock.SCRATCH, floating=[1, 2]))
        self.assertEqual(state, {1: False, 2: True})

    def test_no_tree(self):
        state = {1: True}
        dock.remember_floating(state, None)
        self.assertEqual(state, {1: True})


class MaximizedOutputs(unittest.TestCase):
    def out(self, name, **win):
        t = tree("1", floating=[1])["nodes"][0]
        t["name"] = name
        t["nodes"][0]["floating_nodes"][0].update(win)
        return t

    def test_only_visible_maximized_windows_count(self):
        t = {"type": "root", "nodes": [
            self.out("A", maximized=True, visible=True),
            self.out("B", maximized=True, visible=False),    # other workspace or minimized
            self.out("C", maximized=False, visible=True),
            self.out("D", visible=True)]}
        self.assertEqual(swayipc.maximized_outputs(t), {"A"})


class DisplayFit(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = tmp.name
        patch = mock.patch.object(display_fit, "DRM", self.dir)
        patch.start()
        self.addCleanup(patch.stop)

    def modes(self, connector, text):
        os.makedirs(os.path.join(self.dir, connector))
        with open(os.path.join(self.dir, connector, "modes"), "w") as f:
            f.write(text)

    def out(self, name, w, h, active=True):
        return {"name": name, "active": active, "current_mode": {"width": w, "height": h}}

    def test_first_mode_is_preferred(self):
        self.modes("card0-Virtual-1", "1920x1080\n1024x768\n")
        self.assertEqual(display_fit.preferred_mode("Virtual-1"), (1920, 1080))
        self.assertIsNone(display_fit.preferred_mode("Virtual-2"))

    def test_changes_only_where_needed(self):
        self.modes("card0-Virtual-1", "1920x800\n")
        self.modes("card0-Virtual-2", "1024x768\n")
        self.modes("card0-Virtual-3", "100x50\n")
        self.modes("card0-Virtual-4", "")
        outputs = [self.out("Virtual-1", 1280, 800), self.out("Virtual-2", 1024, 768),
                   self.out("Virtual-3", 1024, 768), self.out("Virtual-4", 1024, 768),
                   self.out("Virtual-1", 1280, 800, active=False)]
        self.assertEqual(list(display_fit.wanted_changes(outputs)), [("Virtual-1", (1920, 800))])

    def test_user_mode_wins(self):
        conf = os.path.join(self.dir, "sway")
        os.makedirs(conf)
        for text, expected in (("output * bg /x.png fill\n", False), ("# output X mode 1x1\n", False),
                               ("output Virtual-1 mode 1280x720\n", True),
                               ("output * scale 1 resolution 800x600\n", True)):
            with open(os.path.join(conf, "config"), "w") as f:
                f.write(text)
            with mock.patch.dict(os.environ, {"XDG_CONFIG_HOME": self.dir}):
                self.assertEqual(display_fit.user_sets_mode(), expected, text)


if __name__ == "__main__":
    unittest.main()
