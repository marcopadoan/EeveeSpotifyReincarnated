#!/usr/bin/env python3

import plistlib
import subprocess
import tempfile
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "Tools" / "strip-ipa.sh"


def write_plist(path, values):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("wb") as handle:
        plistlib.dump(values, handle)


def create_ipa(path):
    payload = path / "Payload"
    spotify = payload / "Spotify.app"
    spotify.mkdir(parents=True)

    write_plist(
        spotify / "Info.plist",
        {
            "CFBundleIdentifier": "com.spotify.client",
            "CFBundleShortVersionString": "9.2.2",
        },
    )
    write_plist(
        spotify / "Watch" / "Info.plist",
        {
            "CFBundleIdentifier": "com.spotify.client.watchkitapp",
            "WKCompanionAppBundleIdentifier": "com.spotify.client",
        },
    )
    write_plist(
        spotify / "PlugIns" / "Spotify.appex" / "Info.plist",
        {"CFBundleIdentifier": "com.spotify.client.extension"},
    )

    ipa = path / "EeveeSpotify.ipa"
    with zipfile.ZipFile(ipa, "w", zipfile.ZIP_DEFLATED) as archive:
        for file in payload.rglob("*"):
            if file.is_file():
                archive.write(file, file.relative_to(path))
    return ipa


def archive_names(ipa):
    with zipfile.ZipFile(ipa) as archive:
        return set(archive.namelist())


with tempfile.TemporaryDirectory(prefix="eevee-strip-test.") as tmp:
    tmp = Path(tmp)
    ipa = create_ipa(tmp)
    subprocess.run([str(SCRIPT), str(ipa)], check=True)
    names = archive_names(ipa)
    assert not any("Watch" in name or "appex" in name for name in names), names

with tempfile.TemporaryDirectory(prefix="eevee-watch-strip-test.") as tmp:
    tmp = Path(tmp)
    ipa = create_ipa(tmp)
    subprocess.run([str(SCRIPT), "--watch-only", str(ipa)], check=True)
    names = archive_names(ipa)
    assert not any("Watch" in name for name in names), names
    assert any("Spotify.appex/Info.plist" in name for name in names), names

print("Strip IPA tests passed")
