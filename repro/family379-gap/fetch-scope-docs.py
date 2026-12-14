#!/usr/bin/env python3
"""Pin the upstream `lean/docs/*.md` scope documents of the openai/math corpus.

Every family that carries a Lean formalization gets one scope document under
`lean/docs/`.  At the pinned commit 0a7d702 there are 252 of them, ~390 KB in
total -- small enough to keep the whole corpus in the repository, so the
cross-family census can be re-derived **offline, with no network and no
credentials**, from the clone alone.

Every document is verified against the GitHub contents API: the listing for
`lean/docs` at the pinned commit publishes each blob's byte count and its git
blob sha1, and both are checked locally, so a file that is not byte-identical
to the upstream blob is refused rather than stored.

Channels (the raw CDN is unreliable from this network, the git protocol is
not):

  git   blobless sparse clone + `git archive` -- the corpus route; one pass,
        exact upstream bytes (`core.autocrlf=false`, otherwise this machine's
        `core.autocrlf=true` rewrites LF into CRLF on checkout)
  raw   raw.githubusercontent.com -- fast for a handful of files
  api   contents API with `Accept: application/vnd.github.raw` -- rate limited
        to 60 requests/hour, so it is only a last resort

    python repro/family379-gap/fetch-scope-docs.py --check      # offline verify
    python repro/family379-gap/fetch-scope-docs.py --index DIR   # re-index a copy
    python repro/family379-gap/fetch-scope-docs.py --sync        # re-pin the corpus to a new sha
    python repro/family379-gap/fetch-scope-docs.py               # fetch the corpus
    python repro/family379-gap/fetch-scope-docs.py --channel raw --focus

Nothing here compiles Lean, and nothing here reads a `paper.pdf`.
"""

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
SCOPE = os.path.join(HERE, "evidence", "scope")
MANIFEST = os.path.join(SCOPE, "manifest.json")

API = "https://api.github.com/repos/openai/math"
RAW = "https://raw.githubusercontent.com/openai/math/%s/lean/docs/%s"
UPSTREAM = "ssh://git@ssh.github.com:443/openai/math.git"
# openai/math commit the corpus and the Comparator sources are pinned at; both
# sets were verified against it with two digests each (sha256 and git blob sha1).
PINNED_REF = "0a7d702ba75db81ba09de7600adeefcd637588c1"
# The four families the conclusion ledger talks about.
FOCUS = ("107.md", "109.md", "130.md", "379.md")
USER_AGENT = "ai-theory-app-radar/family379-gap"

MANUSCRIPT_RE = re.compile(r"preprints/([^/\)\s]+)/")
CHALLENGE_RE = re.compile(r"\.\./ComparatorChallenges/([A-Za-z0-9_]+)\.lean(?:#L\d+(?:-L\d+)?)?\)")


def get(url, timeout=60, accept=None):
    headers = {"User-Agent": USER_AGENT}
    if accept:
        headers["Accept"] = accept
    request = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return response.read()


def blob_sha1(data):
    """The git blob object id of `data` -- the digest the contents API publishes."""
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def normalized(data):
    """The bytes with the line endings normalised to LF."""
    return data.replace(b"\r\n", b"\n").replace(b"\r", b"\n")


def run_git(args, cwd=None):
    result = subprocess.run(["git"] + args, cwd=cwd, capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError("git %s failed: %s" % (" ".join(args), result.stderr.strip()))
    return result.stdout.strip()


def listing(ref):

    """The upstream directory listing at `ref` (one API call for the corpus)."""
    payload = json.loads(get("%s/contents/lean/docs?ref=%s" % (API, ref)).decode("utf-8"))
    entries = {}
    for item in payload:
        if item.get("name", "").endswith(".md"):
            entries[item["name"]] = {"size": item["size"], "blob_sha1": item["sha"]}
    if not entries:
        raise ValueError("no scope documents at %s" % ref)
    return entries


def fetch_bytes(name, ref, tries=3):
    """One document, with a fallback channel.

    raw.githubusercontent.com resets connections now and then from this network,
    so every file is retried before the contents API is used as the second
    channel.  The API is rate limited to 60 requests/hour, so it only serves the
    files raw could not deliver.
    """
    last = None
    for attempt in range(tries):
        try:
            return get(RAW % (ref, name), timeout=20)
        except Exception as error:  # noqa: BLE001
            last = error
            time.sleep(1.0 * (attempt + 1))
    try:
        return get("%s/contents/lean/docs/%s?ref=%s" % (API, name, ref),
                   timeout=30, accept="application/vnd.github.raw")
    except Exception as error:  # noqa: BLE001
        raise RuntimeError("%s: raw failed (%s), contents API failed (%s)"
                           % (name, last, error))


def channel_git(ref, dest_dir):
    """Fetch the whole corpus through the git protocol (exact upstream bytes)."""
    work = os.path.join(tempfile.gettempdir(), "math-scope-%s" % ref[:8])
    if not os.path.isdir(os.path.join(work, ".git")):
        run_git(["clone", "--filter=blob:none", "--no-checkout", "--depth", "1", UPSTREAM, work])
    run_git(["fetch", "--depth", "1", "origin", ref], cwd=work)
    tarball = os.path.join(tempfile.gettempdir(), "math-lean-docs-%s.tar" % ref[:8])
    # core.autocrlf=false: this machine's git would otherwise rewrite LF into
    # CRLF while archiving, and the bytes would no longer be the upstream blob.
    run_git(["-c", "core.autocrlf=false", "archive", "--format=tar", "--output=" + tarball,
             ref, "lean/docs"], cwd=work)
    unpacked = os.path.join(tempfile.gettempdir(), "math-scope-docs-%s" % ref[:8])
    if os.path.isdir(unpacked):
        shutil.rmtree(unpacked)
    os.makedirs(unpacked, exist_ok=True)
    subprocess.run(["tar", "-xf", tarball, "-C", unpacked], check=True)
    source = os.path.join(unpacked, "lean", "docs")
    os.makedirs(dest_dir, exist_ok=True)
    for name in sorted(os.listdir(source)):
        if not name.endswith(".md"):
            continue
        with open(os.path.join(source, name), "rb") as handle:
            data = handle.read()
        with open(os.path.join(dest_dir, name), "wb") as handle:
            handle.write(data)
    return sorted(name for name in os.listdir(dest_dir) if name.endswith(".md"))


def channel_raw(ref, names, dest_dir):
    """Fetch file by file through raw.githubusercontent.com."""
    os.makedirs(dest_dir, exist_ok=True)
    missing = []
    for name in names:
        data = None
        for attempt in range(2):
            try:
                data = get(RAW % (ref, name), timeout=20)
                break
            except Exception as error:  # noqa: BLE001
                if attempt:
                    print("FAIL %s: %s" % (name, error))
                else:
                    time.sleep(1.0)
        if data is None:
            missing.append(name)
            continue
        with open(os.path.join(dest_dir, name), "wb") as handle:
            handle.write(data)
    return missing


def write_manifest(ref, entries, names):
    records = []
    for name in names:
        path = os.path.join(SCOPE, name)
        with open(path, "rb") as handle:
            data = normalized(handle.read())
        text = data.decode("utf-8", errors="replace")
        records.append({
            "name": name,
            "family": name[:-3],
            "bytes": len(data),
            "sha256": hashlib.sha256(data).hexdigest(),
            "git_blob_sha1": entries[name]["blob_sha1"],
            "lines": data.count(b"\n") + 1,
            "manuscripts": sorted(set(MANUSCRIPT_RE.findall(text))),
            "challenge_files": sorted(set(CHALLENGE_RE.findall(text))),
        })
    manifest = {
        "schema": "ai-theory-app-radar/family379-scope-docs",
        "schema_version": 2,
        "repo": "openai/math",
        "ref": ref,
        "ref_sha": ref,
        "source": "目录清单：%s/contents/lean/docs?ref=<sha>（1 次 API 调用）；正文通道：git 归档 / "
                  "raw.githubusercontent.com / contents API" % API,
        "caveat": "取件按 40 位 sha 钉版。sha256 与 git_blob_sha1 均对上游 blob 的 LF 字节计算；"
                  "本机 core.autocrlf=true 会把工作副本转成 CRLF，故核对前先归一。scope 文档是上游的"
                  "自然语言陈述面，不是 Lean 证明体。",
        "corpus": {
            "upstream_docs": len(entries),
            "upstream_bytes": sum(item["size"] for item in entries.values()),
            "pinned_here": len(records),
        },
        "focus": list(FOCUS),
        "files": records,
    }
    with open(MANIFEST, "w", encoding="utf-8", newline="\n") as handle:
        json.dump(manifest, handle, ensure_ascii=False, indent=2)
        handle.write("\n")
    return manifest


def check():
    with open(MANIFEST, encoding="utf-8") as handle:
        manifest = json.load(handle)
    problems = []
    for entry in manifest["files"]:
        path = os.path.join(SCOPE, entry["name"])
        if not os.path.isfile(path):
            problems.append("%s missing" % entry["name"])
            continue
        with open(path, "rb") as handle:
            blob = normalized(handle.read())
        if hashlib.sha256(blob).hexdigest() != entry["sha256"]:
            problems.append("%s sha256" % entry["name"])
        if len(blob) != entry["bytes"]:
            problems.append("%s bytes" % entry["name"])
        if blob_sha1(blob) != entry["git_blob_sha1"]:
            problems.append("%s git blob sha1" % entry["name"])
    on_disk = sorted(name for name in os.listdir(SCOPE) if name.endswith(".md"))
    listed = sorted(entry["name"] for entry in manifest["files"])
    for name in sorted(set(on_disk) - set(listed)):
        problems.append("%s is not in the manifest" % name)
    for name in sorted(set(listed) - set(on_disk)):
        problems.append("%s is in the manifest but not on disk" % name)
    if problems:
        print("DRIFT: " + ", ".join(problems[:12]))
        if len(problems) > 12:
            print("DRIFT: ... and %d more" % (len(problems) - 12))
        return 1
    print("OK: %d/%d scope documents match evidence/scope/manifest.json (ref_sha=%s)"
          % (len(listed), len(listed), manifest["ref_sha"]))
    return 0


def index(directory, ref):
    """Verify a local copy against the upstream listing and rewrite the manifest."""
    entries = listing(ref)
    names = sorted(name for name in os.listdir(directory) if name.endswith(".md"))
    problems = []
    for name in names:
        with open(os.path.join(directory, name), "rb") as handle:
            data = normalized(handle.read())
        item = entries.get(name)
        if item is None:
            problems.append("%s is not an upstream scope document" % name)
            continue
        if len(data) != item["size"]:
            problems.append("%s: %d bytes, upstream says %d" % (name, len(data), item["size"]))
        elif blob_sha1(data) != item["blob_sha1"]:
            problems.append("%s: not the upstream blob" % name)
    if problems:
        print("REFUSED: " + ", ".join(problems[:12]))
        return 1
    for name in names:
        with open(os.path.join(directory, name), "rb") as handle:
            data = normalized(handle.read())
        with open(os.path.join(SCOPE, name), "wb") as handle:
            handle.write(data)
    manifest = write_manifest(ref, entries, names)
    print("indexed %d document(s); upstream corpus has %d" % (len(names), len(entries)))
    print("wrote %s" % os.path.relpath(MANIFEST, HERE).replace(os.sep, "/"))
    return 0 if manifest["corpus"]["pinned_here"] == len(entries) else 1


def fetch(ref, channel, focus_only):
    entries = listing(ref)
    names = sorted(entries)
    if focus_only:
        names = [name for name in names if name in FOCUS]
    os.makedirs(SCOPE, exist_ok=True)
    if channel == "git":
        channel_git(ref, SCOPE)
        names = sorted(name for name in os.listdir(SCOPE) if name.endswith(".md"))
        if focus_only:
            for name in list(names):
                if name not in FOCUS:
                    os.remove(os.path.join(SCOPE, name))
            names = list(FOCUS)
    elif channel == "raw":
        missing = channel_raw(ref, names, SCOPE)
        if missing:
            print("raw left %d file(s) behind; falling back to the git channel" % len(missing))
            channel_git(ref, SCOPE)
            names = sorted(name for name in os.listdir(SCOPE) if name.endswith(".md"))
    else:
        raise ValueError("unknown channel %r" % channel)
    manifest = write_manifest(ref, entries, names)
    print("wrote %s (%d document(s) pinned, upstream corpus %d)"
          % (os.path.relpath(MANIFEST, HERE).replace(os.sep, "/"),
             manifest["corpus"]["pinned_here"], len(entries)))
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true", help="offline: verify local files against the manifest")
    parser.add_argument("--index", metavar="DIR", help="verify a local copy against upstream and rewrite the manifest")
    parser.add_argument("--sync", action="store_true",
                        help="re-pin the corpus: verify what is here, fetch what is missing")
    parser.add_argument("--channel", default="git", choices=("git", "raw"), help="fetch channel (default: git)")
    parser.add_argument("--focus", action="store_true", help="fetch only the four focus families")
    parser.add_argument("--ref", default=PINNED_REF, help="commit to fetch (default: the pinned sha)")
    args = parser.parse_args(argv)
    if args.check:
        return check()
    if args.index:
        return index(args.index, args.ref)
    if args.sync:
        return sync(args.ref)
    return fetch(args.ref, args.channel, args.focus)


def sync(ref):
    """Re-pin the corpus to `ref`: verify what we have, fetch what is missing.

    A document that is already in the corpus is verified against the upstream
    blob digest and kept; a document that is new is fetched and verified the
    same way.  A document that upstream changed is *not* silently replaced:
    the mismatch is reported, because a changed scope document means the census
    has to be re-derived rather than re-used.
    """
    entries = listing(ref)
    os.makedirs(SCOPE, exist_ok=True)
    kept, added, drifted, failed = 0, 0, [], []
    for name in sorted(entries):
        path = os.path.join(SCOPE, name)
        if os.path.isfile(path):
            with open(path, "rb") as handle:
                data = normalized(handle.read())
            if blob_sha1(data) == entries[name]["blob_sha1"]:
                kept += 1
                continue
            drifted.append(name)
            continue
        try:
            data = fetch_bytes(name, ref)
        except RuntimeError as error:
            failed.append(str(error))
            print("FAIL %s" % error)
            continue
        if blob_sha1(data) != entries[name]["blob_sha1"]:
            failed.append("%s: not the upstream blob" % name)
            print("FAIL %s: not the upstream blob" % name)
            continue
        with open(path, "wb") as handle:
            handle.write(data)
        added += 1
    if drifted:
        print("DRIFT: %d document(s) changed upstream and were kept as they are:"
              % len(drifted))
        for name in drifted:
            print("  %s" % name)
    if failed:
        print("FAIL: %d document(s) could not be fetched; the manifest was left untouched"
              % len(failed))
        return 1
    names = sorted(name for name in os.listdir(SCOPE) if name.endswith(".md"))
    manifest = write_manifest(ref, entries, names)
    print("sync @ %s: %d kept, %d added, %d drifted; corpus now %d document(s)"
          % (ref[:12], kept, added, len(drifted), manifest["corpus"]["pinned_here"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
