# Herobrine: The Watcher

A three-stage atmospheric encounter mod for Minecraft Java 26.3 + Fabric.

## Version 0.3.0

### Herobrine's three personalities
1. **The Watcher** — stays far away, quietly observes and vanishes when stared at.
2. **The Mimic** — appears closer and uses misleading sounds and movement to confuse the player.
3. **The Hunter** — closes distance more confidently and creates rare close encounters. It does not attack or damage the player.

Progression is based on sightings: stage 2 begins after the third sighting; stage 3 after the sixth. The current sighting count is held for the active server session and resets when the server fully stops.

### World events and items
- Cursed shrines and Watcher Shards.
- Rare abandoned camps with a Cursed Journal.
- Rare underground ritual rooms, generated only in already-open caves. The mod does not dig tunnels or replace solid terrain to make space.
- Mirror Fragment: right-click to sense whether an apparition is nearby.
- Warding Charm: right-click while an apparition is close to repel it. Each charm item is one charge; stacks hold up to three.

### Configuration
A config screen is available from the mod's gear button in Mod Menu (optional; install separately).
- Enable or disable all Herobrine encounters.
- Toggle the optional close-encounter sound (off by default).
- Adjust custom ambient sound and music volumes independently in 10% steps.

Settings are saved to config/herobrine.json. In single-player, changes apply to the integrated server. On a dedicated server, configure the server's own file.

### Audio and safety
Three original music tracks and five original sound effects are generated during the build. The mod only uses Minecraft gameplay APIs and does not interact with files, browsers, accounts or other applications. Herobrine never deals damage.

## Requirements
- Minecraft Java 26.3
- Fabric Loader 0.20.1 or newer
- Fabric API 0.170.0+26.3
- Java 25

## Build and install
Run Gradle build; the JAR is created in build/libs. Put the JAR and matching Fabric API JAR in the Minecraft mods folder. Install Mod Menu separately to use the config screen.
