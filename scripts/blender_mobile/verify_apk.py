#!/usr/bin/env python3
"""Verify that a Blender Android FULL APK contains its native runtime and IO add-ons."""

from __future__ import annotations

import argparse
import hashlib
import io
import sys
import zipfile
from pathlib import Path

OUTER_REQUIRED = (
    "AndroidManifest.xml",
    "classes.dex",
    "lib/arm64-v8a/libblender.so",
    "lib/arm64-v8a/libpython3_13_bin.so",
    "assets/blender_runtime.zip",
)

RUNTIME_PREFIXES = (
    "scripts/addons_core/io_scene_fbx/",
    "scripts/addons_core/io_scene_gltf2/",
    "scripts/addons_core/io_anim_bvh/",
    "scripts/addons_core/io_curve_svg/",
    "scripts/addons_core/cycles/",
    "datafiles/assets/",
    "datafiles/usd/",
)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("apk", type=Path)
    args = parser.parse_args()

    apk = args.apk.resolve()
    if not apk.is_file():
        print(f"FAIL: APK not found: {apk}", file=sys.stderr)
        return 2

    try:
        with zipfile.ZipFile(apk) as outer:
            outer_names = set(outer.namelist())
            missing_outer = [name for name in OUTER_REQUIRED if name not in outer_names]
            if missing_outer:
                raise ValueError("missing APK entries: " + ", ".join(missing_outer))

            native = outer.getinfo("lib/arm64-v8a/libblender.so")
            if native.file_size < 1_000_000:
                raise ValueError("libblender.so is unexpectedly small")

            runtime_data = outer.read("assets/blender_runtime.zip")
            with zipfile.ZipFile(io.BytesIO(runtime_data)) as runtime:
                runtime_names = set(runtime.namelist())
                missing_runtime = [
                    prefix for prefix in RUNTIME_PREFIXES
                    if not any(name.startswith(prefix) for name in runtime_names)
                ]
                if missing_runtime:
                    raise ValueError(
                        "runtime payload is missing required directories: "
                        + ", ".join(missing_runtime)
                    )

    except (OSError, zipfile.BadZipFile, KeyError, ValueError) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1

    digest = hashlib.sha256(apk.read_bytes()).hexdigest()
    print("PASS: APK has Android manifest, DEX, ARM64 Blender/Python runtimes,")
    print("      Cycles add-on, essentials assets, USD plugin data and format add-ons.")
    print(f"APK: {apk}")
    print(f"Size: {apk.stat().st_size:,} bytes")
    print(f"SHA-256: {digest}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
