#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Sign firmware built on GitHub and put it in the web flasher.

    python tools/firmware_release.py import <folder>   sign, check and install the images
    git commit                                         commit docs/firmware
    python tools/firmware_release.py pin               point versions.json at that commit

<folder> holds the unpacked firmware-* artifacts from the Build Firmware workflow.
Signed files to attach to a release go in dist/firmware/.
"""

import argparse
import json
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT))
import sign_ota  # noqa: E402

TARGETS = Path(__file__).resolve().parent / "firmware_targets.json"
FLASHER = ROOT / "docs" / "firmware"
VERSIONS = FLASHER / "versions.json"
DIST = ROOT / "dist" / "firmware"
PARTS = ("bootloader", "partitions", "boot_app0")
CHIP_IDS = {"s3": 9, "c3": 5, "c5": 23}
GROUPS = {"all": None, "freenove": ("s3_devkitc", "s3_devkitc_nomesh"), "xiao_c5": ("xiao_c5",)}


def version():
    found = re.search(r'#define FW_VERSION\s+"([\d.]+)"', (ROOT / "src" / "protocol.h").read_text(encoding="utf-8"))
    if not found:
        raise ValueError("no FW_VERSION in src/protocol.h")
    return found.group(1)


def targets(group):
    entries = json.loads(TARGETS.read_text(encoding="utf-8"))
    boards = GROUPS[group]
    if boards is None:
        return [t for t in entries if t.get("published", True)]
    return [t for t in entries if t["board"] in boards]


def chip_id(board):
    for key in ("c5", "c3", "s3"):
        if re.search(rf"(^|_){key}(_|$)", board):
            return CHIP_IDS[key]
    return 0


def smallest_slot(table):
    sizes = [
        int.from_bytes(table[i + 8:i + 12], "little")
        for i in range(0, len(table) - 31, 32)
        if table[i:i + 2] == b"\xaa\x50" and table[i + 2] == 0
    ]
    if not sizes:
        raise ValueError("partition table has no app slot")
    return min(sizes)


def find(folder, name):
    hits = [p for p in folder.rglob(name) if p.is_file()]
    if len(hits) != 1:
        raise ValueError(f"expected one {name}, found {len(hits)}")
    return hits[0]


def check(target, app, table, public):
    label = f"{target['role']}-{target['board']}"
    if app[0] != sign_ota.APP_MAGIC or app[12] != chip_id(target["board"]):
        raise ValueError(f"{label}: not an image for this board")
    if app[-sign_ota.TRAILER_LEN:-sign_ota.SIG_LEN] == sign_ota.MAGIC:
        raise ValueError(f"{label}: already signed")
    if public not in app:
        raise ValueError(f"{label}: does not contain this repo's update key")
    if version().encode() not in app:
        raise ValueError(f"{label}: is not version {version()}")
    if len(app) + sign_ota.TRAILER_LEN > smallest_slot(table):
        raise ValueError(f"{label}: too big for its app slot")


def cmd_matrix(args):
    print("matrix=" + json.dumps(targets(args.group)))
    print(f"version=v{version()}")


def cmd_import(args):
    source = Path(args.folder)
    key = Path(args.key).expanduser()
    public = sign_ota.key_public_raw(key)
    if public != sign_ota.header_public_raw():
        raise ValueError(f"{key} does not match src/ota_pubkey.h")
    with tempfile.TemporaryDirectory() as tmp:
        staged = []
        # Nothing in the repo changes until every image has passed.
        for target in targets("all"):
            stem = f"oui-spy-{target['role']}-{target['board']}-v{version()}"
            work = Path(tmp) / f"{target['role']}-{target['board']}"
            work.mkdir()
            shutil.copyfile(find(source, f"{stem}.bin"), work / "firmware.bin")
            for part in PARTS:
                shutil.copyfile(find(source, f"{stem}-{part}.bin"), work / f"{part}.bin")
            check(target, (work / "firmware.bin").read_bytes(), (work / "partitions.bin").read_bytes(), public)
            if sign_ota.cmd_sign(argparse.Namespace(key=str(key), files=[str(work / "firmware.bin")])):
                raise ValueError(f"could not sign {work.name}")
            staged.append((stem, work))
        DIST.mkdir(parents=True, exist_ok=True)
        for stem, work in staged:
            (FLASHER / work.name).mkdir(exist_ok=True)
            shutil.copyfile(work / "firmware.bin", DIST / f"{stem}.bin")
            with tarfile.open(DIST / f"{stem}-usb.tar.gz", "w:gz") as tar:
                for part in (*PARTS, "firmware"):
                    shutil.copyfile(work / f"{part}.bin", FLASHER / work.name / f"{part}.bin")
                    suffix = "" if part == "firmware" else f"-{part}"
                    info = tarfile.TarInfo(f"{stem}{suffix}.bin")
                    info.size = (work / f"{part}.bin").stat().st_size
                    with open(work / f"{part}.bin", "rb") as f:
                        tar.addfile(info, f)
    print(f"{len(staged)} images signed. Commit docs/firmware, then run: python tools/firmware_release.py pin")


def git(*args):
    return subprocess.run(["git", "-C", str(ROOT), *args], check=True, capture_output=True, text=True).stdout.strip()


def cmd_pin(args):
    if git("status", "--porcelain", "--", "docs/firmware"):
        raise ValueError("commit docs/firmware first")
    names = [f"{t['role']}-{t['board']}" for t in targets("all")]
    if sign_ota.cmd_verify(argparse.Namespace(files=[str(FLASHER / n / "firmware.bin") for n in names])):
        raise ValueError("docs/firmware holds images that are not signed with this repo's key")
    entries = [e for e in json.loads(VERSIONS.read_text(encoding="utf-8")) if e["version"] != version()]
    entries.insert(0, {"version": version(), "ref": git("rev-parse", "HEAD"), "targets": names})
    VERSIONS.write_text(json.dumps(entries, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(f"versions.json: {version()} -> {entries[0]['ref'][:9]}. Commit it.")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    matrix = sub.add_parser("matrix", help="print the build list for GitHub Actions")
    matrix.add_argument("group", choices=GROUPS)
    matrix.set_defaults(func=cmd_matrix)
    imp = sub.add_parser("import", help="sign images and copy them into docs/firmware")
    imp.add_argument("folder")
    imp.add_argument("--key", default=str(sign_ota.DEFAULT_KEY))
    imp.set_defaults(func=cmd_import)
    sub.add_parser("pin", help="record the current commit as this version's firmware").set_defaults(func=cmd_pin)
    args = parser.parse_args()
    try:
        args.func(args)
    except (OSError, ValueError, subprocess.CalledProcessError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
