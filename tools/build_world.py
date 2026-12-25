#!/usr/bin/env python3
"""Build a playable Minecraft Java 26.3 world and standalone datapack ZIP."""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import threading
import urllib.request
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"


def download_json(url: str) -> dict:
    request = urllib.request.Request(
        url,
        headers={"User-Agent": "InfiniteLibraryMapBuilder/1.0"},
    )
    with urllib.request.urlopen(request, timeout=45) as response:
        return json.loads(response.read().decode("utf-8"))


def download_file(url: str, destination: Path) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    request = urllib.request.Request(
        url,
        headers={"User-Agent": "InfiniteLibraryMapBuilder/1.0"},
    )
    with urllib.request.urlopen(request, timeout=90) as response:
        destination.write_bytes(response.read())


def zip_folder(source: Path, destination: Path, root_name: str | None = None) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(destination, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as archive:
        for path in sorted(source.rglob("*")):
            if path.is_file():
                relative = path.relative_to(source)
                arcname = Path(root_name) / relative if root_name else relative
                archive.write(path, arcname.as_posix())


def run_server(server_dir: Path) -> str:
    command = ["java", "-Xms1G", "-Xmx3G", "-jar", "server.jar", "nogui"]
    process = subprocess.Popen(
        command,
        cwd=server_dir,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        encoding="utf-8",
        errors="replace",
        bufsize=1,
    )
    output: list[str] = []
    stop_sent = threading.Event()

    def collect_output() -> None:
        assert process.stdout is not None
        for line in process.stdout:
            output.append(line)
            print(line, end="", flush=True)
            if "Done (" in line and not stop_sent.is_set():
                if process.stdin is not None:
                    try:
                        process.stdin.write("scoreboard objectives add lb_state dummy\n")
                        process.stdin.write("scoreboard objectives add lb_pages dummy\n")
                        process.stdin.write("function library:build/start\n")
                        process.stdin.write("say INFINITE_LIBRARY_BUILD_OK\n")
                        process.stdin.write("stop\n")
                        process.stdin.flush()
                        stop_sent.set()
                    except (BrokenPipeError, OSError):
                        pass

    reader = threading.Thread(target=collect_output, daemon=True)
    reader.start()
    try:
        process.wait(timeout=240)
    except subprocess.TimeoutExpired:
        process.kill()
        process.wait(timeout=20)
        raise RuntimeError("Minecraft server did not finish startup within 240 seconds.")
    finally:
        reader.join(timeout=15)

    log = "".join(output)
    if process.returncode != 0:
        raise RuntimeError(f"Minecraft server exited with code {process.returncode}.")
    error_markers = (
        "Couldn't load tag minecraft:load",
        "Couldn't load function library:",
        "Failed to load function library:",
        "Failed to parse function library:",
        "Unknown function library:build/start",
        "Unknown function",
    )
    for marker in error_markers:
        if marker in log:
            raise RuntimeError(f"Datapack validation failed: {marker}")
    if "Done (" not in log:
        raise RuntimeError("Minecraft server did not report a completed startup.")
    return log


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--version", default="26.3")
    args = parser.parse_args()

    if DIST.exists():
        shutil.rmtree(DIST)
    DIST.mkdir(parents=True, exist_ok=True)

    datapack_dir = DIST / "datapack"
    subprocess.run(
        [sys.executable, str(ROOT / "tools" / "build_map.py"), "--output", str(datapack_dir)],
        cwd=ROOT,
        check=True,
    )

    datapack_zip = DIST / "Infinite-Library-Datapack-26.3.zip"
    zip_folder(datapack_dir, datapack_zip)

    print(f"Resolving official Minecraft server {args.version}...")
    manifest = download_json("https://piston-meta.mojang.com/mc/game/version_manifest_v2.json")
    version_entry = next(
        (item for item in manifest.get("versions", []) if item.get("id") == args.version),
        None,
    )
    if version_entry is None:
        raise RuntimeError(f"Minecraft version {args.version} was not found in Mojang's manifest.")
    version_data = download_json(version_entry["url"])
    server_url = version_data.get("downloads", {}).get("server", {}).get("url")
    if not server_url:
        raise RuntimeError(f"No official server download was listed for Minecraft {args.version}.")

    server_dir = DIST / "server_build"
    world_dir = server_dir / "world"
    (world_dir / "datapacks").mkdir(parents=True, exist_ok=True)
    download_file(server_url, server_dir / "server.jar")
    shutil.copytree(datapack_dir, world_dir / "datapacks" / "infinite_library")

    (server_dir / "eula.txt").write_text("eula=true\n", encoding="utf-8")
    properties = "\n".join([
        "level-name=world",
        "level-type=minecraft:flat",
        'generator-settings={"biome":"minecraft:plains","layers":[{"block":"minecraft:bedrock","height":1},{"block":"minecraft:dirt","height":2},{"block":"minecraft:grass_block","height":1}]} '.rstrip(),
        "generate-structures=false",
        "level-seed=26032603",
        "gamemode=adventure",
        "force-gamemode=true",
        "difficulty=peaceful",
        "hardcore=false",
        "white-list=false",
        "online-mode=false",
        "max-players=1",
        "spawn-protection=0",
        "view-distance=8",
        "simulation-distance=6",
        "motd=Бесконечная библиотека | Java 26.3",
        "enable-query=false",
        "enable-rcon=false",
        "server-port=25565",
    ]) + "\n"
    (server_dir / "server.properties").write_text(properties, encoding="utf-8")

    log = run_server(server_dir)
    (DIST / "server-validation.log").write_text(log, encoding="utf-8")

    level_dat = world_dir / "level.dat"
    region_files = list(world_dir.rglob("*.mca"))
    print("World folder entries:", sorted(p.name for p in world_dir.iterdir()) if world_dir.exists() else "missing")
    print("Saved region paths:", [str(p.relative_to(world_dir)) for p in region_files])
    if not level_dat.is_file():
        raise RuntimeError("The server did not create level.dat.")
    if not region_files:
        raise RuntimeError("The world has no saved region files after the explicit build function call.")
    if "INFINITE_LIBRARY_BUILD_OK" not in log:
        raise RuntimeError("The server did not confirm execution of the map build function.")

    world_zip = DIST / "Infinite-Library-Minecraft-26.3.zip"
    zip_folder(world_dir, world_zip, "Бесконечная библиотека")

    print(f"World ZIP: {world_zip} ({world_zip.stat().st_size} bytes)")
    print(f"Datapack ZIP: {datapack_zip} ({datapack_zip.stat().st_size} bytes)")
    print(f"Saved region files: {len(region_files)}")
    print("Build completed.")


if __name__ == "__main__":
    main()
