#!/usr/bin/env python3
"""Audit the pinned Android FULL CMake profile before building Blender."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

REQUIRED_ON = {
    "WITH_CYCLES": "Cycles renderer",
    "WITH_CYCLES_EMBREE": "Embree acceleration",
    "WITH_CODEC_FFMPEG": "FFmpeg video codecs",
    "WITH_USD": "USD import/export",
    "WITH_MATERIALX": "MaterialX",
    "WITH_OPENVDB": "OpenVDB",
    "WITH_ALEMBIC": "Alembic",
    "WITH_LLVM": "LLVM support",
    "WITH_OPENIMAGEDENOISE": "Open Image Denoise",
    "WITH_CYCLES_PATH_GUIDING": "Cycles path guiding",
    "WITH_MOD_FLUID": "fluid simulation",
    "WITH_MOD_OCEANSIM": "ocean simulation",
    "WITH_FFTW3": "FFTW",
    "WITH_MANIFOLD": "Manifold boolean solver",
    "WITH_GMP": "GMP",
    "WITH_LIBMV": "motion tracking library",
    "WITH_DRACO": "Draco compression",
    "WITH_HARU": "PDF export",
    "WITH_RUBBERBAND": "animation retiming",
    "WITH_PYTHON": "Python API",
    "WITH_OPENIMAGEIO": "OpenImageIO",
    "WITH_OPENSUBDIV": "OpenSubdiv",
    "WITH_TBB": "TBB",
    "WITH_IO_WAVEFRONT_OBJ": "Wavefront OBJ support",
}

KNOWN_ANDROID_EXCLUSIONS = {
    "WITH_CYCLES_OSL": "OSL bitcode compilation is not wired into this Android build.",
    "WITH_JOLT": "Jolt is absent from this Android dependency set.",
    "WITH_KTX": "KTX is absent from this Android dependency set.",
    "WITH_OPENTIMELINEIO": "OpenTimelineIO is absent from this Android dependency set.",
    "WITH_XR_OPENXR": "OpenXR is not part of this Android profile.",
    "WITH_INPUT_NDOF": "Desktop 3D-mouse input is not part of this Android profile.",
    "WITH_CYCLES_DEVICE_CUDA": "CUDA is not an Android Adreno backend.",
    "WITH_CYCLES_DEVICE_OPTIX": "OptiX is not an Android Adreno backend.",
    "WITH_CYCLES_DEVICE_HIP": "HIP is not part of this Android ARM64 profile.",
    "WITH_CYCLES_DEVICE_ONEAPI": "oneAPI is not part of this Android ARM64 profile.",
}


def read_toggles(path: Path) -> dict[str, bool]:
    values: dict[str, bool] = {}
    pattern = re.compile(
        r"^\s*set\s*\(\s*(WITH_[A-Z0-9_]+)\s+(ON|OFF)\s+CACHE\s+BOOL\b",
        re.IGNORECASE,
    )
    for line in path.read_text(encoding="utf-8").splitlines():
        match = pattern.search(line)
        if match:
            values[match.group(1).upper()] = match.group(2).upper() == "ON"
    return values


def effective_profile(source: Path) -> dict[str, bool]:
    directory = source / "build_files" / "android"
    common = read_toggles(directory / "android_features_common.cmake")
    full = read_toggles(directory / "android_features_full.cmake")
    # CMake includes common first and then applies the full-profile overrides.
    return {**common, **full}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source-dir", required=True, type=Path)
    args = parser.parse_args()

    source = args.source_dir.resolve()
    profile = effective_profile(source)
    missing = [name for name in REQUIRED_ON if profile.get(name) is not True]
    if missing:
        print("FAIL: required FULL features are missing or OFF:")
        for name in missing:
            print(f"  - {name}: {REQUIRED_ON[name]} (current={profile.get(name)!r})")
        return 1

    addon_root = source / "scripts" / "addons_core"
    required_addons = {
        "io_scene_fbx": "FBX",
        "io_scene_gltf2": "glTF/GLB",
        "io_anim_bvh": "BVH motion capture",
        "io_curve_svg": "SVG curves",
    }
    addon_missing = [
        name for name in required_addons
        if not (addon_root / name).is_dir()
    ]
    if addon_missing:
        print("FAIL: required format add-ons are missing:")
        for name in addon_missing:
            print(f"  - {name}: {required_addons[name]}")
        return 1

    print("PASS: Android FULL profile keeps every required feature ON.")
    for name, description in REQUIRED_ON.items():
        print(f"  ON  {name}: {description}")

    print("\nKnown exclusions in the pinned Android source:")
    for name, reason in KNOWN_ANDROID_EXCLUSIONS.items():
        state = profile.get(name)
        if state is False:
            print(f"  OFF {name}: {reason}")
        elif state is True:
            print(f"  ON  {name}: exclusion no longer applies; re-check device support.")
        else:
            print(f"  unset {name}: verify the CMake default before claiming support.")

    print("\nBundled format add-ons present:")
    for name, description in required_addons.items():
        print(f"  OK  {description}: scripts/addons_core/{name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
