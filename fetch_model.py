"""Bundle Webots assets from the same release as the simulator."""
from pathlib import Path, PurePosixPath
import posixpath
import re
import time
from urllib.request import urlopen

BASE = "https://raw.githubusercontent.com/cyberbotics/webots/R2025a/projects/"
MODEL = "robots/gctronic/e-puck/protos/E-puck.proto"
RESOURCE = re.compile(r'"([^"\n]+\.(?:proto|png|jpg|jpeg|obj|dae|stl|wrl))"', re.I)


def download(name):
    for attempt in range(3):
        try:
            with urlopen(BASE + name, timeout=25) as response:
                data = response.read()
            if not data or data.startswith(b"version https://git-lfs"):
                raise ValueError(f"Invalid Webots resource: {name}")
            return data
        except OSError:
            if attempt == 2:
                raise
            time.sleep(2 ** attempt)


def bundle(folder, read=download):
    seen = set()

    def save(name):
        if name in seen:
            return
        if name.startswith(("/", "../")) or ":" in name:
            raise ValueError(f"Invalid resource path: {name}")
        seen.add(name)
        print("Webots asset:", name, flush=True)
        data = read(name)
        dest = folder / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        if name.endswith(".proto"):
            text = data.decode("utf-8")
            if not text.startswith("#VRML_SIM"):
                raise ValueError(f"Not a PROTO: {name}")
            parent = str(PurePosixPath(name).parent)

            def local(match):
                ref = match.group(1)
                if ref.startswith("webots://projects/"):
                    path = ref[len("webots://projects/"):]
                else:
                    path = posixpath.join(parent, ref)
                path = posixpath.normpath(path)
                save(path)
                return '"' + posixpath.relpath(path, parent) + '"'

            lines = [line if line.lstrip().startswith("#") else RESOURCE.sub(local, line)
                     for line in text.splitlines()]
            data = ("\n".join(lines) + "\n").encode()
        dest.write_bytes(data)

    save(MODEL)
    print(f"Webots model ready: {len(seen)} files")


if __name__ == "__main__":
    bundle(Path("projects"))
