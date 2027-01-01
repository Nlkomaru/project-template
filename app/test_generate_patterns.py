"""Tests for deterministic geometric pattern generation."""

from __future__ import annotations

import html
from pathlib import Path

import numpy as np
from PIL import Image

from generate_patterns import (
    HEIGHT,
    INDEX_FILENAME,
    PHYLLO_FILENAME,
    SPIRO_FILENAME,
    WIDTH,
    generate,
)


def _load_rgb(path: Path) -> np.ndarray:
    with Image.open(path) as img:
        assert img.mode == "RGB"
        assert img.size == (WIDTH, HEIGHT)
        return np.asarray(img)


def test_outputs_exist_with_expected_dimensions_and_variance(tmp_path: Path) -> None:
    generate(tmp_path, "abc1234")

    for filename in (SPIRO_FILENAME, PHYLLO_FILENAME):
        arr = _load_rgb(tmp_path / filename)
        assert arr.std() > 10.0

    index_html = (tmp_path / INDEX_FILENAME).read_text(encoding="utf-8")
    assert SPIRO_FILENAME in index_html
    assert PHYLLO_FILENAME in index_html
    assert "abc1234" in index_html
    assert "corner-shape: squircle" in index_html


def test_generation_is_deterministic(tmp_path: Path) -> None:
    first = tmp_path / "run-a"
    second = tmp_path / "run-b"

    generate(first, "deadbeef")
    generate(second, "deadbeef")

    for filename in (SPIRO_FILENAME, PHYLLO_FILENAME):
        assert np.array_equal(_load_rgb(first / filename), _load_rgb(second / filename))

    assert (first / INDEX_FILENAME).read_text(encoding="utf-8") == (
        second / INDEX_FILENAME
    ).read_text(encoding="utf-8")


def test_index_html_escapes_sha(tmp_path: Path) -> None:
    raw_sha = '<script>alert("x")</script>&\'sha'
    generate(tmp_path, raw_sha)

    index_html = (tmp_path / INDEX_FILENAME).read_text(encoding="utf-8")
    assert raw_sha not in index_html
    assert html.escape(raw_sha, quote=True) in index_html
