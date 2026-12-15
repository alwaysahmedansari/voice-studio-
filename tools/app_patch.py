"""Fail-closed, idempotent patch of pinned Audiops source."""
from pathlib import Path
import argparse

UPSTREAM = 'https://github.com/sayedshaun/audiops.git'
REVISION = 'ce1cb7e708b791021be64e9a8f24f6f1edc3a784'
BRAND = 'Voice Studio'  # Working name, not a cleared trademark.
PACKAGE = 'com.ahmed.voicestudio'
SCREEN = 'shared/src/commonMain/kotlin/com/audiops/app/ui/AudiopsScreen.kt'
LABEL = '<string name="app_name">Audiops</string>'
NEW_LABEL = f'<string name="app_name">{BRAND}</string>'
RULES = {
    'app/build.gradle.kts': [('applicationId = "com.audiops.app"', f'applicationId = "{PACKAGE}"')],
    'app/src/main/res/values/strings.xml': [(LABEL, NEW_LABEL)],
    'shared/src/commonMain/composeResources/values/strings.xml': [
        (LABEL, NEW_LABEL),
        ('<string name="home_subtitle">On-device audio AI. Nothing leaves your phone.</string>',
         '<string name="home_subtitle">Offline voice restoration and mastering.</string>'),
    ],
    SCREEN: [
        ('val recent = state.recentTools(limit = columns)',
         'val recent = state.recentTools(limit = columns).filter { it in studioTools }'),
        ('ToolCategory.entries.forEach { category ->',
         'ToolCategory.entries.filter { category -> studioTools.any { it.category == category } }.forEach { category ->'),
        ('Tool.entries.filter { it.category == category }.chunked(perRow)',
         'Tool.entries.filter { it.category == category && it in studioTools }.chunked(perRow)'),
        ('val tool = sounds.kind.suggestedTool?.takeIf { it !in unsupported }',
         'val tool = sounds.kind.suggestedTool?.takeIf { it !in unsupported && it in studioTools }'),
        ('private val TileMinWidth = 160.dp',
         'private val studioTools = setOf(Tool.ENHANCE, Tool.DENOISE, Tool.EQUALIZER, Tool.VOLUME, Tool.TRIM, Tool.ANALYZE)\n\nprivate val TileMinWidth = 160.dp'),
    ],
}

def check_license(root):
    for name in ('LICENSE', 'NOTICE'):
        if not (root / name).is_file() or not (root / name).stat().st_size:
            raise ValueError(f'Missing original {name}')

def patch(root):
    root = Path(root)
    check_license(root)
    changes = {}
    for name, rules in RULES.items():
        path = root / name
        text = path.read_text(encoding='utf-8')
        for old, new in rules:
            if text.count(new) == 1:
                # For changes whose replacement contains the old anchor, count outside it.
                if old in text.replace(new, '', 1):
                    raise ValueError(f'Ambiguous patched anchor: {name}: {old}')
                continue
            if text.count(old) != 1:
                raise ValueError(f'Unexpected upstream anchor: {name}: {old}')
            text = text.replace(old, new, 1)
        changes[path] = text
    for path, text in changes.items():
        path.write_text(text, encoding='utf-8')
    verify(root)

def verify(root):
    root = Path(root)
    check_license(root)
    for name, rules in RULES.items():
        text = (root / name).read_text(encoding='utf-8')
        for old, new in rules:
            if text.count(new) != 1 or old in text.replace(new, '', 1):
                raise ValueError(f'Patch verification failed: {name}: {old}')
    if 'namespace = "com.audiops.app"' not in (root/'app/build.gradle.kts').read_text():
        raise ValueError('Original Kotlin namespace changed')

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('source', type=Path)
    parser.add_argument('--verify', action='store_true')
    args = parser.parse_args()
    (verify if args.verify else patch)(args.source)
    print('Voice Studio patch verified')
