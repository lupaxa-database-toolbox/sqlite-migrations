"""Version metadata tests."""

from __future__ import annotations

import re

from lupaxa.sqlite_migrations.version import __version__, get_version

_SEMVERISH = re.compile(r"^\d+\.\d+(\.\d+)?([\-+].*)?$")


def test_version_semver_shape() -> None:
    assert _SEMVERISH.match(__version__)
    assert _SEMVERISH.match(get_version())


def test_get_version_matches_dunder() -> None:
    assert get_version() == __version__
