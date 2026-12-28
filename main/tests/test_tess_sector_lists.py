import gzip
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import tess_sector_lists as T  # noqa: E402

SPOC_LIST = """#!/bin/sh
curl -C - -L -o tess2025232030459-s0096-0000000002760710-0293-s_lc.fits https://mast.stsci.edu/api/v0.1/Download/file/?uri=mast:TESS/product/tess2025232030459-s0096-0000000002760710-0293-s_lc.fits
curl -C - -L -o tess2025232030459-s0096-0000000005632856-0293-s_lc.fits https://mast.stsci.edu/api/v0.1/Download/file/?uri=mast:TESS/product/tess2025232030459-s0096-0000000005632856-0293-s_lc.fits
"""
HLSP_LIST = """#!/bin/sh
curl -f --create-dirs -C - --output 's0080/target/0000/0001/3298/1430/hlsp_tess-spoc_tess_phot_0000000132981430-s0080_tess_v1_lc.fits' 'https://mast.stsci.edu/api/v0.1/Download/file/?uri=mast:HLSP/tess-spoc/s0080/target/0000/0001/3298/1430/hlsp_tess-spoc_tess_phot_0000000132981430-s0080_tess_v1_lc.fits'
"""


def test_parse_lists_of_both_products():
    spoc = T.parse_list(SPOC_LIST)
    assert spoc == {2760710: "mast:TESS/product/tess2025232030459-s0096-0000000002760710-0293-s_lc.fits",
                    5632856: "mast:TESS/product/tess2025232030459-s0096-0000000005632856-0293-s_lc.fits"}
    hlsp = T.parse_list(HLSP_LIST)
    assert list(hlsp) == [132981430]
    assert hlsp[132981430].startswith("mast:HLSP/tess-spoc/s0080/")


def test_index_ignores_stray_sector_numbers():
    html = '<a href="tesscurl_sector_2_lc.sh"> <a href="tesscurl_sector_109_lc.sh"> <a href="tesscurl_sector_1751_lc.sh">'
    assert T.parse_index(html, T.SPOC) == [2, 109]
    html = '<a href="hlsp_tess-spoc_tess_phot_s0086_tess_v1_dl-lc.sh"><a href="hlsp_tess-spoc_tess_phot_s0001_tess_v1_dl-tp.sh">'
    assert T.parse_index(html, T.TESS_SPOC) == [86]


def test_target_path_matches_the_lightkurve_cache_layout(tmp_path):
    spoc = T.target_path(tmp_path, "mast:TESS/product/tess2018206045859-s0001-0000000008196324-0120-s_lc.fits")
    assert spoc == tmp_path / "mastDownload/TESS/tess2018206045859-s0001-0000000008196324-0120-s/tess2018206045859-s0001-0000000008196324-0120-s_lc.fits"
    hlsp = T.target_path(tmp_path, "mast:HLSP/tess-spoc/s0011/target/x/hlsp_tess-spoc_tess_phot_0000000000001307-s0011_tess_v1_lc.fits")
    assert hlsp == tmp_path / "mastDownload/HLSP/hlsp_tess-spoc_tess_phot_0000000000001307-s0011_tess_v1_tp/hlsp_tess-spoc_tess_phot_0000000000001307-s0011_tess_v1_lc.fits"
    # the downloaded files are found again by the local inventory, so an interrupted run continues
    for path in (spoc, hlsp):
        path.parent.mkdir(parents=True)
        path.write_bytes(b"SIMPLE")
    assert T.local_sectors([tmp_path]) == {8196324: {1}, 1307: {11}}


def test_spoc_preferred_and_only_requested_stars():
    lists = {T.SPOC: {5: {1: "mast:TESS/product/a-s0005-0000000000000001-x-s_lc.fits"}},
             T.TESS_SPOC: {5: {1: "mast:HLSP/tess-spoc/b"}, 6: {1: "mast:HLSP/tess-spoc/c", 2: "mast:HLSP/tess-spoc/d"}}}
    out = T.availability(lists, {1})
    assert out == {1: {5: "mast:TESS/product/a-s0005-0000000000000001-x-s_lc.fits", 6: "mast:HLSP/tess-spoc/c"}}


def test_priority_hz_first_then_evidence_and_missing_order():
    rows = [(10, "ZU_HEISS", 90.0), (20, "KONSERVATIVE_HZ", 10.0), (30, "ZU_HEISS", 50.0), (20, "ZU_HEISS", 99.0),
            (40, "OPT_HZ_INNEN", None)]
    assert T.priority(rows) == [20, 40, 10, 30]
    available = {20: {3: "u3", 1: "u1"}, 10: {2: "u2"}}
    assert T.missing_downloads([20, 10], available, {20: {1}}) == [(20, 3, "u3"), (10, 2, "u2")]


def test_cached_lists_are_used_and_only_newest_refreshed(tmp_path, monkeypatch):
    calls = []

    def fake_fetch(url, timeout=120.0):
        calls.append(url)
        if url == T.INDEX[T.SPOC]:
            return b'tesscurl_sector_1_lc.sh tesscurl_sector_2_lc.sh tesscurl_sector_3_lc.sh'
        if url == T.INDEX[T.TESS_SPOC]:
            raise OSError("down")
        return SPOC_LIST.encode()

    monkeypatch.setattr(T, "fetch", fake_fetch)
    old = T.cache_file(tmp_path, T.SPOC, 1)
    old.parent.mkdir(parents=True)
    old.write_bytes(gzip.compress(json.dumps({"7": "mast:TESS/product/x"}).encode()))
    lists = T.load_lists(tmp_path, time.time() + 60, log=lambda m: None)
    assert lists[T.SPOC][1] == {7: "mast:TESS/product/x"}          # finished sector: cache kept, not fetched
    assert sorted(lists[T.SPOC]) == [1, 2, 3] and lists[T.TESS_SPOC] == {}
    assert not any(u.endswith("tesscurl_sector_1_lc.sh") for u in calls)
    # deadline already passed: nothing fetched, cache still used
    calls.clear()
    lists = T.load_lists(tmp_path / "empty", time.time() - 1, log=lambda m: None)
    assert lists[T.SPOC] == {}
    assert all(u in T.INDEX.values() or u.startswith(T.AWS) for u in calls)   # only indexes, no sector list


SPOC_URI = "mast:TESS/product/tess2025232030459-s0096-0000000002760710-0293-s_lc.fits"
HLSP_URI = "mast:HLSP/tess-spoc/s0080/target/0000/0001/3298/1430/hlsp_tess-spoc_tess_phot_0000000132981430-s0080_tess_v1_lc.fits"


def test_aws_keys_round_trip():
    assert T.aws_key(SPOC_URI) == ("tess/public/tid/s0096/0000/0000/0276/0710/"
                                   "tess2025232030459-s0096-0000000002760710-0293-s_lc.fits")
    assert T.aws_key(HLSP_URI) == HLSP_URI.replace("mast:HLSP/", "mast/hlsp/")
    for uri in (SPOC_URI, HLSP_URI):
        assert T.uri_from_key(T.aws_key(uri)) == uri
    assert T.uri_from_key("tess/public/tid/s0096/0000/0000/0080/0254/x-s0001-s0096-0000000000800254-01071_dvt.fits") is None


def test_download_prefers_aws_and_falls_back_to_mast(tmp_path, monkeypatch):
    calls = []

    def fake_fetch(url, timeout=120.0):
        calls.append(url)
        if url.startswith(T.AWS):
            raise OSError("404")
        return b"SIMPLE  = T"

    monkeypatch.setattr(T, "fetch", fake_fetch)
    T.download(SPOC_URI, tmp_path / "a" / "x_lc.fits")
    assert calls[0].startswith(T.AWS) and calls[1].startswith(T.DOWNLOAD)
    calls.clear()
    monkeypatch.setattr(T, "fetch", lambda url, timeout=120.0: calls.append(url) or b"SIMPLE  = T")
    T.download(SPOC_URI, tmp_path / "b" / "x_lc.fits")
    assert len(calls) == 1 and calls[0].startswith(T.AWS)       # MAST not touched when AWS has the file


def test_lists_fall_back_to_the_aws_bucket_listing(tmp_path, monkeypatch):
    page = ("<ListBucketResult><Key>tess/public/tid/s0096/0000/0000/0276/0710/"
            "tess2025232030459-s0096-0000000002760710-0293-s_lc.fits</Key>"
            "<Key>tess/public/tid/s0096/0000/0000/0276/0710/tess2025232030459-s0096-0000000002760710-0293-s_tp.fits</Key>"
            "<IsTruncated>false</IsTruncated></ListBucketResult>")
    prefixes = ("<ListBucketResult><Prefix>tess/public/tid/</Prefix><Prefix>tess/public/tid/s0096/</Prefix>"
                "<Prefix>tess/public/tid/s1751/</Prefix><IsTruncated>false</IsTruncated></ListBucketResult>")

    def fake_fetch(url, timeout=120.0):
        if not url.startswith(T.AWS):
            raise OSError("503")                                  # MAST index and lists down
        if "delimiter" in url:
            return (prefixes if "tess%2Fpublic%2Ftid" in url else "<IsTruncated>false</IsTruncated>").encode()
        return page.encode()

    monkeypatch.setattr(T, "fetch", fake_fetch)
    lists = T.load_lists(tmp_path, time.time() + 60, log=lambda m: None)
    assert lists[T.SPOC] == {96: {2760710: SPOC_URI}}
    assert lists[T.TESS_SPOC] == {}
