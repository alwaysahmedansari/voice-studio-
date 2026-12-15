import tempfile
import unittest
from pathlib import Path
from app_patch import patch, verify

class PatchTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        files = {
            'LICENSE': 'Apache License\n', 'NOTICE': 'Original attribution\n',
            'app/build.gradle.kts': 'namespace = "com.audiops.app"\napplicationId = "com.audiops.app"\n',
            'app/src/main/res/values/strings.xml': '<resources><string name="app_name">Audiops</string></resources>',
            'shared/src/commonMain/composeResources/values/strings.xml': '<resources><string name="app_name">Audiops</string><string name="home_subtitle">On-device audio AI. Nothing leaves your phone.</string></resources>',
            'shared/src/commonMain/kotlin/com/audiops/app/ui/AudiopsScreen.kt': '''val recent = state.recentTools(limit = columns)
ToolCategory.entries.forEach { category ->
                    item(key = "title-${category.name}")
Tool.entries.filter { it.category == category }.chunked(perRow)
val tool = sounds.kind.suggestedTool?.takeIf { it !in unsupported }
private val TileMinWidth = 160.dp
''',
        }
        for name, value in files.items():
            p = self.root / name
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(value)
    def test_patch_and_verify(self):
        patch(self.root)
        verify(self.root)
    def test_idempotent(self):
        patch(self.root)
        before = {p: p.read_bytes() for p in self.root.rglob('*') if p.is_file()}
        patch(self.root)
        self.assertEqual(before, {p: p.read_bytes() for p in before})
    def test_preserves_attribution_and_namespace(self):
        patch(self.root)
        self.assertEqual((self.root/'NOTICE').read_text(), 'Original attribution\n')
        self.assertIn('namespace = "com.audiops.app"', (self.root/'app/build.gradle.kts').read_text())
    def test_fails_before_writing_on_drift(self):
        p = self.root/'shared/src/commonMain/kotlin/com/audiops/app/ui/AudiopsScreen.kt'
        p.write_text('unexpected upstream')
        before = (self.root/'app/build.gradle.kts').read_bytes()
        with self.assertRaises(ValueError): patch(self.root)
        self.assertEqual(before, (self.root/'app/build.gradle.kts').read_bytes())
    def test_missing_license_fails(self):
        (self.root/'LICENSE').unlink()
        with self.assertRaises(ValueError): patch(self.root)

if __name__ == '__main__': unittest.main()
