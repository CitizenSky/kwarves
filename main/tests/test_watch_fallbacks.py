import io
import sys
from pathlib import Path
from unittest import mock

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import watch_astro_data as W  # noqa: E402

VIZIER = b"#Title: Gaia DR3 Part 1. Main source\n#Name: I/355/gaiadr3\n#Name: I/355/paramp\n"
AWS = b"<ListBucketResult><Prefix>gaia/</Prefix><CommonPrefixes><Prefix>gaia/gaia_dr3/</Prefix></CommonPrefixes></ListBucketResult>"


def answering(**bodies):
    def fake(url, *a, **k):
        u = url if isinstance(url, str) else url.full_url
        for key, body in bodies.items():
            if key in u:
                return io.BytesIO(body)
        raise OSError("down")
    return fake


def test_gaia_release_from_vizier_when_esa_is_down():
    with mock.patch.object(W, "urlopen", answering(vizier=VIZIER)):
        assert W.fetch_gaia_release() == 3


def test_gaia_release_from_aws_when_vizier_is_down_too():
    with mock.patch.object(W, "urlopen", answering(stpubdata=AWS)):
        assert W.fetch_gaia_release() == 3


def test_newer_release_is_seen_on_the_mirrors():
    newer = VIZIER + b"#Name: I/999/gaiadr4\n"
    with mock.patch.object(W, "urlopen", answering(vizier=newer)):
        assert W.fetch_gaia_release() == 4


def test_all_gaia_endpoints_down_still_raises():
    with mock.patch.object(W, "urlopen", answering()):
        with pytest.raises(RuntimeError):
            W.fetch_gaia_release()


def test_tess_falls_back_to_the_newest_aws_sectors():
    import tess_sector_lists as L
    with mock.patch.object(W, "fetch_tess_sectors_mast", side_effect=OSError("503")), \
         mock.patch.object(L, "aws_sectors", return_value=[107, 108, 109, 110]), \
         mock.patch.object(L, "aws_list", side_effect=lambda p, s: {11: "u", 22: "u"} if s == 110 else {11: "u"}):
        out = W.fetch_tess_sectors([11, 22, 33])
    assert out == {11: {108, 109, 110}, 22: {110}, 33: set()}


def test_mast_answer_is_used_when_mast_works():
    with mock.patch.object(W, "fetch_tess_sectors_mast", return_value={1: {5}}) as mast, \
         mock.patch.object(W, "fetch_tess_sectors_aws") as aws:
        assert W.fetch_tess_sectors([1]) == {1: {5}}
    mast.assert_called_once() and aws.assert_not_called()
