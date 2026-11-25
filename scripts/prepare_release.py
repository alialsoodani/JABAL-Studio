"""Prepare Windows version metadata, runtime notices and a build manifest."""
from __future__ import annotations

import argparse
import json
import platform
import shutil
import subprocess
import sys
import tomllib
from importlib.metadata import distribution
from pathlib import Path

from PyInstaller.utils.win32.versioninfo import FixedFileInfo, StringFileInfo, StringStruct, StringTable, VarFileInfo, VarStruct, VSVersionInfo


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    version = tomllib.loads((root / "pyproject.toml").read_text(encoding="utf-8"))["project"]["version"]
    from jabal import __version__
    if version != __version__:
        raise ValueError("Project and application versions must match")
    args.output.mkdir(parents=True, exist_ok=True)
    numbers = tuple(int(part) for part in version.split(".")) + (0,)
    info = VSVersionInfo(
        ffi=FixedFileInfo(filevers=numbers, prodvers=numbers, mask=0x3F, flags=0,
                          OS=0x40004, fileType=1, subtype=0, date=(0, 0)),
        kids=[StringFileInfo([StringTable("040904B0", [
            StringStruct("CompanyName", "JABAL Studio"),
            StringStruct("FileDescription", "JABAL Studio audio enhancement"),
            StringStruct("FileVersion", version),
            StringStruct("InternalName", "JABAL-Studio"),
            StringStruct("OriginalFilename", "JABAL-Studio.exe"),
            StringStruct("ProductName", "JABAL Studio"),
            StringStruct("ProductVersion", version),
        ])]), VarFileInfo([VarStruct("Translation", [1033, 1200])])],
    )
    (args.output / "version-info.txt").write_text(str(info), encoding="utf-8")
    licenses = args.output / "licenses"
    licenses.mkdir(exist_ok=True)
    packages = ("PySide6", "PySide6-Essentials", "PySide6-Addons", "shiboken6",
                "numpy", "scipy", "soundfile", "cffi", "pycparser", "imageio-ffmpeg")
    locked = {package["name"]: package["version"] for package in
              tomllib.loads((root / "uv.lock").read_text(encoding="utf-8"))["package"]}
    manifest = {"version": version, "python": platform.python_version(),
                "architecture": platform.machine(), "packages": {},
                "supported_target": "Windows 11 x64", "windows_12_tested": False}
    for name in packages:
        package = distribution(name)
        if package.version != locked[name.lower().replace("_", "-")]:
            raise ValueError(f"Installed {name} differs from uv.lock")
        manifest["packages"][name] = package.version
        for entry in package.files or ():
            if not any(word in str(entry).lower() for word in ("license", "copying")):
                continue
            source = Path(package.locate_file(entry))
            if source.is_file():
                target = licenses / name / Path(str(entry))
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(source, target)
    for name in ("LICENSE.txt", "LICENSE"):
        python_license = Path(sys.base_prefix) / name
        if python_license.is_file():
            shutil.copy2(python_license, licenses / "PYTHON-LICENSE.txt")
            break
    shutil.copy2(root / "assets/fonts/OFL.txt", licenses / "NOTO-FONT-OFL.txt")
    for name in ("GPL-3.0.txt", "LGPL-3.0.txt", "LGPL-2.1.txt"):
        shutil.copy2(root / "docs/licenses" / name, licenses / name)
    import imageio_ffmpeg
    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    process = subprocess.run([ffmpeg, "-version"], capture_output=True, text=True, check=True,
                             creationflags=subprocess.CREATE_NO_WINDOW)
    (args.output / "ffmpeg-version.txt").write_text(process.stdout, encoding="utf-8")
    (args.output / "build-info.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"Prepared release assets for {version}")


if __name__ == "__main__":
    main()
