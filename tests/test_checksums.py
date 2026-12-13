# SPDX-FileCopyrightText: 2026 Mehmet Timur AKGÜL
# SPDX-License-Identifier: AGPL-3.0-only
import pytest

from twd import checksums


def test_sha256_known_vector(tmp_path):
    p = tmp_path / "abc.txt"
    p.write_bytes(b"abc")
    assert checksums.sha256_file(p) == "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"


def test_roundtrip_and_tamper_detection(tmp_path):
    (tmp_path / "a.bin").write_bytes(b"one")
    (tmp_path / "sub").mkdir()
    (tmp_path / "sub" / "b.bin").write_bytes(b"two")
    sums = tmp_path / "SHA256SUMS"
    checksums.write(["a.bin", "sub/b.bin"], sums, tmp_path)
    assert checksums.verify(sums, tmp_path) == []
    (tmp_path / "sub" / "b.bin").write_bytes(b"tampered")
    assert any(p.startswith("mismatch: sub/b.bin") for p in checksums.verify(sums, tmp_path))
    (tmp_path / "a.bin").unlink()
    assert "missing: a.bin" in checksums.verify(sums, tmp_path)


@pytest.mark.parametrize("line", ["deadbeef  x", "z" * 64 + "  x", "a" * 64 + " x"])
def test_malformed_lines_rejected(line):
    with pytest.raises(ValueError):
        checksums.parse_sums(line + "\n")


def test_duplicate_entries_rejected():
    with pytest.raises(ValueError):
        checksums.parse_sums(("a" * 64 + "  x\n") * 2)


def test_committed_checksums_verify(root):
    assert checksums.verify(root / "checksums" / "SHA256SUMS", root) == []


def test_download_rejects_wrong_digest(tmp_path, monkeypatch):
    """fetch() must refuse and leave nothing behind when the payload does not match the pinned digest."""
    import io
    from twd import download

    class Resp(io.BytesIO):
        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

    monkeypatch.setattr(download.urllib.request, "urlopen", lambda req, timeout=0: Resp(b"payload"))
    dest = tmp_path / "out.bin"
    with pytest.raises(download.ChecksumError):
        download.fetch("https://example.invalid/x", dest, "0" * 64)
    assert not dest.exists() and not list(tmp_path.glob(".part-*"))
    digest = download.fetch("https://example.invalid/x", dest, None)
    assert dest.read_bytes() == b"payload" and digest == checksums.sha256_file(dest)
