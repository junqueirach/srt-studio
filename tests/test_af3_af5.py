"""v0.10.2 · AF3 (download and install an update, file:// fake releases) and AF5 (single instance: the lock is keyed
to the profile, the inbox, and the order close → release → start)."""
import hashlib
import importlib.util
import io
import json
import os
import pathlib
import sys
import zipfile

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import srt_update as U  # noqa: E402

tk = pytest.importorskip("tkinter")


def _load():
    repo = ROOT / "srt_studio.py"
    path = repo if repo.exists() else sorted(ROOT.glob("srt_studio_v*.py"))[-1]
    spec = importlib.util.spec_from_file_location("srt_translator", path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["srt_translator"] = mod
    spec.loader.exec_module(mod)
    return mod


st = _load()


def _zip(entries: dict) -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        for name, data in entries.items():
            z.writestr(name, data)
    return buf.getvalue()


def _release(tmp_path, monkeypatch, zip_bytes, digest="good", sha_file=False):
    rel = tmp_path / "release"
    rel.mkdir()
    zp = rel / "SRT-Studio-0.10.3-win64.zip"
    zp.write_bytes(zip_bytes)
    sha = hashlib.sha256(zip_bytes).hexdigest()
    asset = {"name": zp.name, "browser_download_url": zp.as_uri(), "size": len(zip_bytes)}
    assets = [asset]
    if digest == "good" and not sha_file:
        asset["digest"] = "sha256:" + sha
    elif digest == "bad":
        asset["digest"] = "sha256:" + "0" * 64
    if sha_file:
        sf = rel / (zp.name + ".sha256")
        sf.write_text(f"{sha}  {zp.name}\n", encoding="utf-8")
        assets.append({"name": sf.name, "browser_download_url": sf.as_uri()})
    api = rel / "latest.json"
    api.write_text(json.dumps({"tag_name": "v0.10.3", "html_url": "https://github.com/x/y/releases/tag/v0.10.3",
                               "assets": assets}), encoding="utf-8")
    monkeypatch.setenv(U.ENV_API, api.as_uri())
    return U.release_info("test")


GOOD = {"SRT Studio 0.10.3/SRT Studio.exe": b"MZ new", "SRT Studio 0.10.3/lib/x.dll": b"dll"}


@pytest.mark.parametrize("sha_file", [False, True])
def test_af3_good_release_unpacks_next_to_the_running_folder(tmp_path, monkeypatch, sha_file):
    info = _release(tmp_path, monkeypatch, _zip(GOOD), sha_file=sha_file)
    running = tmp_path / "apps" / "SRT Studio 0.10.2"
    running.mkdir(parents=True)
    (running / "SRT Studio.exe").write_bytes(b"MZ old")
    seen = []
    z = U.download_zip(info, tmp_path / "work", "test", progress=lambda d, t: seen.append(d))
    folder = U.safe_unpack(z, U.target_folder(info["version"], running))
    assert folder == tmp_path / "apps" / "SRT Studio 0.10.3" and (folder / "lib" / "x.dll").read_bytes() == b"dll"
    assert U.new_exe(folder).read_bytes() == b"MZ new" and (running / "SRT Studio.exe").read_bytes() == b"MZ old"
    assert seen and not list((tmp_path / "work").glob("*.part"))


def test_af3_bad_hash_and_no_hash_are_refused(tmp_path, monkeypatch):
    info = _release(tmp_path, monkeypatch, _zip(GOOD), digest="bad")
    with pytest.raises(U.UpdateError, match="checksum"):
        U.download_zip(info, tmp_path / "work", "test")
    assert not list((tmp_path / "work").iterdir())                    # nothing left behind
    info2 = U.release_info("test")
    info2["zip"].pop("sha256", None)
    info2["zip"]["sha256"] = ""
    with pytest.raises(U.UpdateError, match="SHA-256"):
        U.download_zip(info2, tmp_path / "work2", "test")


def test_af3_existing_folder_cancel_and_unsafe_zip(tmp_path, monkeypatch):
    info = _release(tmp_path, monkeypatch, _zip(GOOD))
    z = U.download_zip(info, tmp_path / "work", "test")
    target = tmp_path / "SRT Studio 0.10.3"
    target.mkdir()
    (target / "keep.txt").write_text("mine", encoding="utf-8")
    with pytest.raises(U.UpdateError, match="already exists"):
        U.safe_unpack(z, target)
    assert (target / "keep.txt").read_text(encoding="utf-8") == "mine"
    with pytest.raises(U.UpdateError, match="Cancelled"):
        U.download_zip(info, tmp_path / "work3", "test", cancel=lambda: True)
    assert not list((tmp_path / "work3").iterdir())
    for bad in ({"../evil.exe": b"x"}, {"/abs.exe": b"x"}, {"C:/x.exe": b"x"}):
        zb = tmp_path / "bad.zip"
        zb.write_bytes(_zip(bad))
        with pytest.raises(U.UpdateError, match="unsafe"):
            U.safe_unpack(zb, tmp_path / "out_bad")
        assert not (tmp_path / "out_bad").exists()


def test_af3_only_github_https_without_the_test_hook(monkeypatch):
    monkeypatch.delenv(U.ENV_API, raising=False)
    assert U.url_allowed("https://github.com/junqueirach/srt-studio/releases/download/v1/x.zip")
    assert not U.url_allowed("http://github.com/x.zip") and not U.url_allowed("https://evil.example/x.zip")
    assert not U.url_allowed("file:///C:/x.zip")


# ── AF5 ─────────────────────────────────────────────────────────────────────

def test_af5_lock_and_inbox_are_keyed_to_the_profile(tmp_path):
    a, b = tmp_path / "a" / ".srt_studio_config.json", tmp_path / "b" / ".srt_studio_config.json"
    assert st.instance_key(a) != st.instance_key(b) and st.instance_folder(a) != st.instance_folder(b)
    assert st.instance_folder(a).is_relative_to(tmp_path / "a")
    st.post_to_inbox(st.instance_folder(a), ["C:/films/x.srt"])
    st.post_to_inbox(st.instance_folder(a), [])
    assert st.take_inbox(st.instance_folder(a)) == ["C:/films/x.srt"] and st.take_inbox(st.instance_folder(a)) == []
    assert st.take_inbox(st.instance_folder(b)) == []


@pytest.mark.skipif(os.name != "nt", reason="the named mutex is Windows only")
def test_af5_second_claim_sees_the_first(tmp_path):
    cfg = tmp_path / ".srt_studio_config.json"
    one = st.SingleInstance(cfg)
    two = st.SingleInstance(cfg)
    other = st.SingleInstance(tmp_path / "x" / ".srt_studio_config.json")
    try:
        assert not one.already and two.already and not other.already
    finally:
        for s in (two, other, one):
            s.release()
    three = st.SingleInstance(cfg)
    try:
        assert not three.already                                      # released: a new start is the first again
    finally:
        three.release()


def test_af5_restart_and_update_close_and_release_before_starting(monkeypatch):
    order = []

    class Fake:
        def _on_close(self):
            order.append("close")
            st.App._release_instance(self)

        def __getattr__(self, name):
            raise AttributeError(name)
    f = Fake()
    f._instance = type("S", (), {"release": lambda self: order.append("release")})()
    f._instance_dir = None
    f._inbox_timer = None
    monkeypatch.setattr(st.subprocess, "Popen", lambda *a, **k: order.append("start"))
    st.App._start_other_copy(f, ["new.exe"], cwd=".")
    assert order == ["close", "release", "start"]
