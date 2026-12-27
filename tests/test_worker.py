"""Run the bundled worker checks on the same runtime as Home Assistant."""
from importlib.metadata import distribution
from pathlib import Path
import subprocess
import unittest


class WorkerTests(unittest.TestCase):
    def test_worker_self_checks(self):
        node = distribution("nodejs-wheel-binaries").locate_file("nodejs_wheel/bin/node")
        worker = Path(__file__).resolve().parents[1] / "custom_components/eufy_privacy_mode/worker.mjs"
        subprocess.run([node, worker, "--test"], check=True, timeout=30)
