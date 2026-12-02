# -*- coding: utf-8 -*-
"""Pins build/check_version.py's concrete mods-folder guard on a tmp_path doc tree."""
import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "build"))
import check_version

scan = check_version._scan_concrete_mods_dirs

BS = chr(92)
DOCS = ("README.md", "INSTALL.md", "dist/INSTALL.txt", "installer/readme.txt",
        "installer/readme_other.txt")


def _put(root, rel, text):
    p = root / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")


def _hits(root):
    return sorted((rel, ln) for rel, ln, _ in scan(str(root)))


@pytest.mark.parametrize("rel", DOCS)
@pytest.mark.parametrize("sep", [BS, "/"])
def test_concrete_folder_flagged(tmp_path, rel, sep):
    _put(tmp_path, rel, "Copy to mods" + sep + "2.4.2.0" + sep + " now\n")
    assert _hits(tmp_path) == [(rel, 1)]


@pytest.mark.parametrize("rel", DOCS)
def test_placeholder_not_flagged(tmp_path, rel):
    _put(tmp_path, rel, "mods" + BS + "x.x.x.x" + BS + " or mods/x.x.x.x/\n")
    assert _hits(tmp_path) == []


def test_release_notes_section_exempt(tmp_path):
    _put(tmp_path, "README.md", "## Release notes\nmods/2.4.2.0/\n")
    assert _hits(tmp_path) == []


def test_releases_and_install_heading_not_exempt(tmp_path):
    _put(tmp_path, "README.md", "## Releases & install\nmods/2.4.2.0/\n")
    assert _hits(tmp_path) == [("README.md", 2)]


def test_heading_inside_fence_does_not_exempt(tmp_path):
    _put(tmp_path, "README.md", "```\n## Release notes\n```\nmods/2.4.2.0/\n")
    assert _hits(tmp_path) == [("README.md", 4)]
