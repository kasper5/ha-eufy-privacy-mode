"""One short-lived process per operation. No network listener."""
import asyncio
import json
import os
from importlib.metadata import distribution
from pathlib import Path
from time import monotonic, time

DOMAIN = "eufy_privacy_mode"


class Problem(Exception):
    pass


def executable():
    try:
        path = distribution("nodejs-wheel-binaries").locate_file("nodejs_wheel/bin/node")
        if os.access(path, os.X_OK):
            return str(path)
    except (ImportError, OSError):
        pass
    raise Problem("runtime")


async def call(binary, payload):
    try:
        child = await asyncio.create_subprocess_exec(
            binary, str(Path(__file__).with_name("worker.mjs")),
            stdin=asyncio.subprocess.PIPE, stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.DEVNULL,
            env={"PATH":"/usr/bin:/bin", "LANG":"C.UTF-8"})
    except OSError:
        raise Problem("runtime") from None
    try:
        async with asyncio.timeout(105):
            out, _ = await child.communicate(json.dumps(payload).encode())
    except TimeoutError:
        raise Problem("timeout" if payload["op"] == "read" else "uncertain") from None
    finally:
        if child.returncode is None:
            try:
                child.kill()
            except ProcessLookupError:
                pass
            await child.wait()
    try:
        result = json.loads(out.rsplit(b"\nEUFY_PRIVACY_RESULT ", 1)[1])
    except (ValueError, IndexError):
        raise Problem("runtime" if payload["op"] == "read" else "uncertain") from None
    if not isinstance(result, dict) or child.returncode:
        raise Problem("runtime")
    if result.get("error"):
        raise Problem(result["error"])
    value = result.get("privacy")
    if type(value) is not bool or (payload["op"] != "read" and value != (payload["op"] == "on")):
        raise Problem("uncertain")
    return value


class Camera:
    def __init__(self, hass, config):
        self.hass = hass
        self.config = dict(config)
        self.lock = asyncio.Lock()
        self.value = None
        self.error = None
        self.checked = 0
        self.confirmed_at = 0

    async def perform(self, op="read", code=None):
        async with self.lock:
            if op not in ("read", "on", "off"):
                raise Problem("control")
            payload = dict(self.config, op=op, code=code,
                           dir=self.hass.config.path(".storage", "eufy_privacy_mode_session"))
            try:
                binary = await self.hass.async_add_executor_job(executable)
                self.value = await call(binary, payload)
            except Problem as exc:
                self.value = None
                self.error = str(exc)
                raise
            self.checked = monotonic()
            self.confirmed_at = time()
            self.error = None
            return self.value
