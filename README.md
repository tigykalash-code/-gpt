# Herobrine: The Watcher

Atmospheric Herobrine mod for Minecraft Java 26.3 + Fabric.

## Current prototype (0.1.0)

- Herobrine appears at a distance during dark nights.
- He watches the player and vanishes after the player keeps looking at him.
- Encounters use eerie vanilla sound cues; rare close encounters trigger a sudden Warden roar.
- Some encounters can leave a small cursed shrine with a Watcher Shard.
- Three relic items are registered: Cursed Journal, Watcher Shard and Ritual Token.
- The entity uses a custom Herobrine texture and the vanilla humanoid animation rig.
- All effects happen inside Minecraft. The mod does not inspect or modify files, launch programs, or interact with the operating system.

## Requirements

- Minecraft Java 26.3
- Fabric Loader 0.20.1 or newer
- Fabric API for 26.3
- Java 25

## Build

Run the Gradle build task. The mod JAR is created in build/libs/.
GitHub Actions also builds it on every push and publishes it as a workflow artifact named herobrine-ai-minecraft-26.3.

## Install

Put the mod JAR and the matching Fabric API JAR into the Minecraft mods folder.

## Planned

The first prototype is focused on the encounter loop. Dungeon structures, a custom sound pack, more relic effects, difficulty settings and deeper stalking behaviours are planned for later iterations.
