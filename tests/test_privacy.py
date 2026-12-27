import sys, unittest, tempfile, subprocess
from pathlib import Path
from unittest.mock import patch,AsyncMock
from types import SimpleNamespace

root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/"custom_components/eufy_privacy_mode"))
import bridge

class TestPrivacy(unittest.IsolatedAsyncioTestCase):
 async def test_invalid_operation(self):
  with self.assertRaisesRegex(bridge.Problem,"identity"):
   await bridge.call(bridge.executable(),dict(op="bad",ip="192.168.1.1",serial="invalid"))

 async def test_messages(self):
  for raw,expected in [(b'{"privacy":true}',True),(b'{"privacy":false}',None),(b'{}',None),(b'{"error":"read"}',None),(b'-',None)]:
   mock=SimpleNamespace(returncode=0,communicate=AsyncMock(return_value=(b'\nEUFY_PRIVACY_RESULT '+raw,b'')))
   with patch('asyncio.create_subprocess_exec',return_value=mock):
    try: actual=await bridge.call("node",dict(op="on"))
    except bridge.Problem: actual=None
    self.assertIs(actual,expected)

 async def test_failure(self):
  camera=bridge.Camera(SimpleNamespace(config=PathMock(),async_add_executor_job=AsyncMock(return_value="node")),{})
  with patch.object(bridge,"call",side_effect=[True,bridge.Problem("uncertain")]):
   self.assertTrue(await camera.perform())
   with self.assertRaises(bridge.Problem):await camera.perform("off")
   self.assertIsNone(camera.value)

 def test_manifest(self):
  import json
  directory = root / "custom_components" / bridge.DOMAIN
  manifest = json.loads((directory / "manifest.json").read_text())
  self.assertEqual(manifest["domain"], bridge.DOMAIN)
  for lang in ["sv", "en"]:
   data = json.loads((directory / "translations" / (lang+".json")).read_text())
   self.assertEqual(data["config"]["step"]["user"]["title"],manifest["name"])

class PathMock:
 def path(self,*args):return '/tmp/mock'
