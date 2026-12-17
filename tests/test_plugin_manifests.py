"""Check that the plugin manifests expose every skill in the repository."""

import json
from pathlib import Path

import pytest

_ROOT = Path(__file__).resolve().parents[1]
_PLUGIN_MANIFESTS = [
    ".claude-plugin/plugin.json",
    ".codex-plugin/plugin.json",
    ".cursor-plugin/plugin.json",
]
_MARKETPLACES = [".claude-plugin/marketplace.json", ".agents/plugins/marketplace.json"]
# Fields that each host's plugin manifest must state identically.
_SHARED_FIELDS = [
    "name",
    "version",
    "author",
    "license",
    "description",
    "repository",
    "skills",
]


def _read_json(relative_path):
    return json.loads((_ROOT / relative_path).read_text(encoding="utf-8"))


def _category_paths():
    # Claude Code scans each listed directory one level deep for skills,
    # so the manifests list the category directories, not `skills/`.
    return sorted(
        {
            f"./skills/{path.parent.parent.name}/"
            for path in (_ROOT / "skills").glob("*/*/SKILL.md")
        }
    )


@pytest.mark.parametrize("manifest", _PLUGIN_MANIFESTS)
def test_manifest_lists_each_skill_category(manifest):
    assert sorted(_read_json(manifest)["skills"]) == _category_paths()


@pytest.mark.parametrize("manifest", _PLUGIN_MANIFESTS[1:])
def test_manifest_agrees_with_claude_manifest(manifest):
    claude, other = _read_json(_PLUGIN_MANIFESTS[0]), _read_json(manifest)
    for field in _SHARED_FIELDS:
        assert other[field] == claude[field], field


@pytest.mark.parametrize("marketplace", _MARKETPLACES)
def test_marketplace_serves_the_repository_plugin(marketplace):
    plugin_name = _read_json(_PLUGIN_MANIFESTS[0])["name"]
    (entry,) = _read_json(marketplace)["plugins"]
    source = entry["source"]
    path = source if isinstance(source, str) else source["path"]
    assert (entry["name"], path) == (plugin_name, "./")
