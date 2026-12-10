"""Install the pinned standard Obscura build into this project on Windows x64."""

import hashlib
import os
import platform
import shutil
import tempfile
from pathlib import Path
from urllib.request import urlopen
from zipfile import ZipFile

VERSION = "0.2.8"
URL = (
    f"https://github.com/h4ckf0r0day/obscura/releases/download/v{VERSION}/"
    "obscura-x86_64-windows.zip"
)
ARCHIVE_SHA256 = "467bce9ce8b3c8dbc5759b0da3aa22737b6d2ceba50c819bb602093768a54417"
FILES = {
    "obscura.exe": "f9ce0cc50444b22e68beed1c2b9721efbcfe77a872e31dfd26eddea545695b8f",
    "obscura-worker.exe": "cc5353c931c6314fe223e73a727c2960983d95cb24e50820149f94067af24d20",
    "vcruntime140.dll": "eb1ee979bf02324712346e5bdbfc59c785388bc50d18cc2688aae4b0734915a0",
    "vcruntime140_1.dll": "a14b4a42a2c6df04d6d53a8340816023d953406f7f3d94996c7cab30c414ff63",
}


def verify(path, expected):
    with path.open("rb") as stream:
        checksum = hashlib.file_digest(stream, "sha256").hexdigest()
    if checksum != expected:
        raise SystemExit(f"SHA-256 mismatch for {path.name}")


def main():
    if os.name != "nt" or platform.machine().lower() not in {"amd64", "x86_64"}:
        raise SystemExit("This installer supports Windows x64.")
    runtime = Path(__file__).resolve().parent / "runtime"
    runtime.mkdir(exist_ok=True)
    destination = runtime / f"obscura-{VERSION}"
    if not destination.exists():
        with tempfile.TemporaryDirectory(dir=runtime) as temporary:
            scratch = Path(temporary)
            archive = scratch / "obscura.zip"
            with urlopen(URL, timeout=60) as response, archive.open("wb") as output:
                shutil.copyfileobj(response, output)
            verify(archive, ARCHIVE_SHA256)
            unpacked = scratch / "verified"
            unpacked.mkdir()
            with ZipFile(archive) as source:
                for name, checksum in FILES.items():
                    with source.open(name) as member, (unpacked / name).open("wb") as output:
                        shutil.copyfileobj(member, output)
                    verify(unpacked / name, checksum)
            try:
                unpacked.rename(destination)
            except FileExistsError:
                pass  # Another installation finished while this archive downloaded.
    for name, checksum in FILES.items():
        verify(destination / name, checksum)
    print(f"Verified Obscura {VERSION} at {destination / 'obscura.exe'}")


if __name__ == "__main__":
    main()
