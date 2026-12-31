import refinery


def test_version_is_semver_like():
    parts = refinery.version().split(".")
    assert len(parts) == 3
    assert all(p.isdigit() for p in parts)
