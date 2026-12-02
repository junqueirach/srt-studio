"""SRT Studio — download and install an update (v0.10.2 · AF3 / X3, from RadioSave 0.4's radiosave_update.py).
No Tk here.

* The release is read from GitHub's releases API (no login; nothing about the user is sent).
* "Download and install" (the Windows exe only): the release zip is downloaded as a .part file with progress and
  Cancel, its SHA-256 is checked against the release (a .sha256 asset or the API digest; no checksum = refused),
  and it is unpacked into "SRT Studio <version>" NEXT TO the running folder, which is never touched. An existing
  folder of that name is never overwritten. Unsafe zip entries (absolute paths, "..", drive letters, links) refuse
  the whole zip.
* Only HTTPS GitHub addresses are accepted; SRT_STUDIO_UPDATE_API (tests) points the check at a file:// fake
  release and then allows its file:// assets.
"""
import hashlib
import json
import os
import re
import shutil
import stat
import urllib.error
import urllib.request
import zipfile
from pathlib import Path, PurePosixPath

from srt_i18n import t as t_

RELEASES_API = "https://api.github.com/repos/junqueirach/srt-studio/releases/latest"
ENV_API = "SRT_STUDIO_UPDATE_API"
CHUNK = 1 << 16
MAX_ZIP = 600 * 1024 * 1024           # a release zip larger than this is refused


class UpdateError(Exception):
    """A clear message for the user."""


def api_url() -> str:
    return os.environ.get(ENV_API, "").strip() or RELEASES_API


def _open(url: str, timeout: float, ua: str):
    return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": ua,
                                                                       "Accept": "application/vnd.github+json"}),
                                  timeout=timeout)


def url_allowed(url: str) -> bool:
    if os.environ.get(ENV_API, "").startswith("file:") and (url or "").startswith("file:"):
        return True                                                    # the tests' fake release
    return bool(re.match(r"^https://(github\.com|objects\.githubusercontent\.com|"
                         r"release-assets\.githubusercontent\.com)/", url or ""))


def release_info(ua: str, timeout: float = 15, getter=None) -> dict:
    """{'version', 'page', 'zip': {name, url, size, sha256, sha256_url} or None}. Raises UpdateError."""
    try:
        if getter is not None:
            raw = getter(api_url(), timeout)
        else:
            with _open(api_url(), timeout, ua) as r:
                raw = r.read(2_000_000)
        data = json.loads(raw.decode("utf-8", "replace"))
    except urllib.error.HTTPError as e:
        raise UpdateError(t_('af3.http', code=e.code))
    except Exception as e:
        raise UpdateError(t_('af3.no_github', e=getattr(e, "reason", None) or e))
    tag = str(data.get("tag_name") or "").strip()
    if not re.match(r"^v?\d+(\.\d+){1,3}$", tag):
        raise UpdateError(t_('af3.no_version'))
    assets = data.get("assets") or []
    sums = {(a.get("name") or "")[:-7].lower(): a.get("browser_download_url") or ""
            for a in assets if (a.get("name") or "").lower().endswith(".sha256")}
    pick = None
    for a in assets:
        name = (a.get("name") or "")
        low = name.lower()
        if low.endswith(".zip") and "linux" not in low and "source" not in low:
            digest = str(a.get("digest") or "")
            pick = {"name": name, "url": a.get("browser_download_url") or "", "size": int(a.get("size") or 0),
                    "sha256": digest.split(":", 1)[1].lower() if digest.lower().startswith("sha256:") else "",
                    "sha256_url": sums.get(low, "")}
            break
    return {"version": tag.lstrip("vV"), "page": data.get("html_url") or "", "zip": pick}


def expected_sha256(asset: dict, ua: str, getter=None) -> str:
    if asset.get("sha256"):
        return asset["sha256"]
    if asset.get("sha256_url"):
        if not url_allowed(asset["sha256_url"]):
            raise UpdateError(t_('af3.sum_not_github'))
        if getter is not None:
            text = getter(asset["sha256_url"], 15)
        else:
            with _open(asset["sha256_url"], 15, ua) as r:
                text = r.read(10_000)
        m = re.search(r"\b([0-9a-fA-F]{64})\b", text.decode("utf-8", "replace"))
        if m:
            return m.group(1).lower()
    raise UpdateError(t_('af3.no_sum'))


def target_folder(version: str, running_folder) -> Path:
    """The new version's folder: next to the running one, never inside it."""
    return Path(running_folder).parent / f"SRT Studio {version}"


def download_zip(info: dict, work_dir, ua: str, progress=None, cancel=None, opener=None, getter=None) -> Path:
    """The verified zip in work_dir. Cancel or a wrong checksum leaves nothing behind."""
    asset = info.get("zip")
    if not asset or not asset.get("url"):
        raise UpdateError(t_('af3.no_zip'))
    if not url_allowed(asset["url"]):
        raise UpdateError(t_('af3.not_github'))
    want = expected_sha256(asset, ua, getter)
    work_dir = Path(work_dir)
    work_dir.mkdir(parents=True, exist_ok=True)
    dest = work_dir / asset["name"]
    part = dest.with_name(dest.name + ".part")
    opener = opener or (lambda u: _open(u, 60, ua))
    h = hashlib.sha256()
    done = 0
    try:
        with opener(asset["url"]) as r, open(part, "wb") as f:
            total = int(getattr(r, "headers", {}).get("Content-Length") or asset.get("size") or 0)
            while True:
                if cancel and cancel():
                    raise UpdateError(t_('af3.cancelled'))
                chunk = r.read(CHUNK)
                if not chunk:
                    break
                done += len(chunk)
                if done > MAX_ZIP:
                    raise UpdateError(t_('af3.too_big'))
                f.write(chunk)
                h.update(chunk)
                if progress:
                    progress(done, total)
        if h.hexdigest().lower() != want:
            raise UpdateError(t_('af3.bad_sum'))
        os.replace(part, dest)
        return dest
    except BaseException:
        try:
            part.unlink()
        except OSError:
            pass
        raise


def _unsafe(name: str, info: zipfile.ZipInfo) -> bool:
    p = PurePosixPath(name.replace("\\", "/"))
    if p.is_absolute() or name.startswith(("/", "\\")) or re.match(r"^[A-Za-z]:", name) or ".." in p.parts:
        return True
    mode = (info.external_attr >> 16) & 0o170000
    return mode == stat.S_IFLNK


def safe_unpack(zip_path, folder) -> Path:
    """Unpack into `folder` (which must not exist) through a .part folder; a zip with one top folder is unpacked
    without it. Refuses unsafe entries before writing anything."""
    folder = Path(folder)
    if folder.exists():
        raise UpdateError(t_('af3.exists', p0=folder.name))
    with zipfile.ZipFile(zip_path) as z:
        infos = z.infolist()
        bad = [i.filename for i in infos if _unsafe(i.filename, i)]
        if bad:
            raise UpdateError(t_('af3.unsafe', p0=bad[0]))
        names = [PurePosixPath(i.filename.replace("\\", "/")) for i in infos if not i.is_dir()]
        tops = {n.parts[0] for n in names if n.parts}
        strip = len(tops) == 1 and all(len(n.parts) > 1 for n in names)
        part = folder.with_name(folder.name + ".part")
        if part.exists():
            shutil.rmtree(part, ignore_errors=True)
        try:
            for i in infos:
                if i.is_dir():
                    continue
                parts = PurePosixPath(i.filename.replace("\\", "/")).parts
                rel = Path(*parts[1:]) if strip else Path(*parts)
                out = part / rel
                out.parent.mkdir(parents=True, exist_ok=True)
                with z.open(i) as src, open(out, "wb") as dst:
                    shutil.copyfileobj(src, dst, CHUNK)
            os.replace(part, folder)
        except BaseException:
            shutil.rmtree(part, ignore_errors=True)
            raise
    return folder


def new_exe(folder) -> Path:
    """The app exe in the unpacked folder ('SRT Studio.exe', or the first .exe at the top)."""
    folder = Path(folder)
    for name in ("SRT Studio.exe", "SRT-Studio.exe"):
        if (folder / name).is_file():
            return folder / name
    exes = sorted(folder.glob("*.exe"))
    if not exes:
        raise UpdateError(t_('af3.no_exe'))
    return exes[0]
