#!/usr/bin/env python3
"""Create a ready-to-import Java 26.3 world by bootstrapping Mojang's vanilla server."""
from __future__ import annotations
import json
import shutil
import subprocess
import time
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "build" / "server"
WORLD = WORK / "ObjectZero"
PACK = ROOT / "build" / "ObjectZero" / "datapack" / "object_zero"
OUTPUT = ROOT / "build" / "Object-Zero-26.3-World.zip"
VERSION = "26.3"

def get_json(url):
    req = urllib.request.Request(url, headers={"User-Agent":"ObjectZeroMapBuilder/1.0"})
    with urllib.request.urlopen(req, timeout=90) as response:
        return json.load(response)

def download(url, path):
    req = urllib.request.Request(url, headers={"User-Agent":"ObjectZeroMapBuilder/1.0"})
    path.parent.mkdir(parents=True, exist_ok=True)
    with urllib.request.urlopen(req, timeout=240) as response, path.open("wb") as target:
        shutil.copyfileobj(response, target)

def start_and_stop(label, extra_wait):
    log_path = WORK / f"{label}.log"
    with log_path.open("w", encoding="utf-8") as log:
        proc = subprocess.Popen(
            ["java","-Xms512M","-Xmx2G","-jar","server.jar","nogui"],
            cwd=WORK, stdin=subprocess.PIPE, stdout=log,
            stderr=subprocess.STDOUT, text=True, bufsize=1
        )
        deadline = time.time() + 360
        while time.time() < deadline:
            if proc.poll() is not None:
                break
            text = log_path.read_text(encoding="utf-8", errors="replace")
            if "Done (" in text:
                break
            time.sleep(1)
        else:
            proc.kill()
            raise TimeoutError("Minecraft server did not become ready")
        if proc.poll() is not None:
            tail = log_path.read_text(encoding="utf-8", errors="replace")[-10000:]
            raise RuntimeError(f"Server exited during startup ({proc.returncode}):\n{tail}")
        time.sleep(extra_wait)
        proc.stdin.write("stop\n")
        proc.stdin.flush()
        try:
            code = proc.wait(timeout=180)
        except subprocess.TimeoutExpired:
            proc.kill()
            raise RuntimeError("Server did not stop cleanly")
    text = log_path.read_text(encoding="utf-8", errors="replace")
    if code != 0:
        raise RuntimeError(f"Server exit code {code}:\n{text[-10000:]}")
    bad = ("Failed to load function","Couldn't load tag","Unknown function",
           "Unknown or incomplete command","Unknown block")
    errors = [line for line in text.splitlines() if any(token in line for token in bad)]
    if errors:
        raise RuntimeError("Datapack or command errors:\n" + "\n".join(errors) + "\n\nFULL SERVER LOG TAIL:\n" + text[-16000:])
    return text

def main():
    if not PACK.exists():
        raise FileNotFoundError(f"Datapack not generated: {PACK}")
    manifest = get_json("https://piston-meta.mojang.com/mc/game/version_manifest_v2.json")
    entry = next((v for v in manifest["versions"] if v["id"] == VERSION), None)
    if entry is None:
        raise RuntimeError(f"Mojang manifest does not contain Minecraft {VERSION}")
    meta = get_json(entry["url"])
    if "server" not in meta.get("downloads", {}):
        raise RuntimeError("Official server download is missing from version metadata")

    if WORK.exists():
        shutil.rmtree(WORK)
    WORK.mkdir(parents=True)
    download(meta["downloads"]["server"]["url"], WORK / "server.jar")
    (WORK / "eula.txt").write_text("eula=true\n", encoding="utf-8")
    properties = [
        "gamemode=adventure","difficulty=normal","level-name=ObjectZero",
        "level-seed=26032603","level-type=minecraft:flat","generate-structures=false",
        "spawn-protection=0","max-players=1","view-distance=8","simulation-distance=6",
        "online-mode=false","enable-command-block=true","allow-flight=true",
        "white-list=false","motd=OBJECT ZERO - Horror Adventure Map",
        "sync-chunk-writes=true","max-tick-time=-1"
    ]
    (WORK / "server.properties").write_text("\n".join(properties)+"\n",encoding="utf-8")

    print("Bootstrapping a clean vanilla Minecraft 26.3 world...")
    start_and_stop("first_boot", 3)
    if not (WORLD / "level.dat").exists():
        raise RuntimeError("Vanilla server did not create level.dat")
    (WORLD / "datapacks").mkdir(exist_ok=True)
    shutil.copytree(PACK, WORLD / "datapacks" / "object_zero")

    print("Installing Object Zero datapack and constructing the map...")
    map_log = start_and_stop("map_boot", 25)
    if not (WORLD / "datapacks" / "object_zero" / "pack.mcmeta").exists():
        raise RuntimeError("Datapack is absent from the final save")

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(OUTPUT,"w",compression=zipfile.ZIP_DEFLATED,compresslevel=7) as archive:
        for path in WORLD.rglob("*"):
            if path.is_file() and path.name != "session.lock":
                archive.write(path, Path("Объект НУЛЬ") / path.relative_to(WORLD))
        readme = ROOT / "build" / "ObjectZero" / "README.txt"
        if readme.exists():
            archive.write(readme,"README-УСТАНОВКА.txt")
    if OUTPUT.stat().st_size < 100_000:
        raise RuntimeError("Output world archive is unexpectedly small")
    print(f"Ready world: {OUTPUT} ({OUTPUT.stat().st_size:,} bytes)")

if __name__ == "__main__":
    main()
