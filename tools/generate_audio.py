#!/usr/bin/env python3
"""Generate original, royalty-free Herobrine ambience and SFX for the mod.
Uses only Python's standard library plus ffmpeg for OGG Vorbis encoding.
"""
import math
import random
import struct
import subprocess
import tempfile
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "src/main/resources/assets/herobrine/sounds"
RATE = 22050
RNG = random.Random(263)

def clamp(value):
    return max(-0.92, min(0.92, value))

def render_ogg(relative_path, duration, sample_fn):
    OUT.joinpath(relative_path).parent.mkdir(parents=True, exist_ok=True)
    ogg_path = OUT / relative_path
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
        wav_path = Path(tmp.name)
    try:
        frames = bytearray()
        count = int(duration * RATE)
        for i in range(count):
            t = i / RATE
            fade_in = min(1.0, t / 0.45)
            fade_out = min(1.0, max(0.0, (duration - t) / 0.65))
            value = clamp(sample_fn(t, duration) * fade_in * fade_out)
            frames.extend(struct.pack("<h", int(value * 32767)))
        with wave.open(str(wav_path), "wb") as wav:
            wav.setnchannels(1)
            wav.setsampwidth(2)
            wav.setframerate(RATE)
            wav.writeframes(frames)
        subprocess.run([
            "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
            "-i", str(wav_path), "-ac", "1", "-c:a", "libvorbis",
            "-q:a", "3", str(ogg_path)
        ], check=True)
    finally:
        wav_path.unlink(missing_ok=True)

def make_drone(base, partials, pulse_hz, air_level, bell_notes, duration):
    phases = [RNG.random() * math.tau for _ in partials]
    noise_state = [0.0]
    def sample(t, total):
        pulse = 0.77 + 0.15 * math.sin(math.tau * pulse_hz * t + 0.8)
        value = 0.23 * math.sin(math.tau * base * t + 0.2 * math.sin(t * 0.06))
        for (freq, amp), phase in zip(partials, phases):
            value += amp * math.sin(math.tau * freq * t + phase + 0.08 * math.sin(t * 0.09))
            value += amp * 0.24 * math.sin(math.tau * (freq * 1.004) * t + phase + 1.2)
        white = RNG.uniform(-1.0, 1.0)
        noise_state[0] += 0.018 * (white - noise_state[0])
        value = value * pulse + noise_state[0] * air_level
        for start, freq in bell_notes:
            q = t - start
            if q >= 0:
                value += 0.055 * (math.sin(math.tau * freq * q)
                                  + 0.24 * math.sin(math.tau * freq * 2.76 * q)) * math.exp(-q * 1.35)
        return value * 0.82
    return sample

def make_whisper():
    state = [0.0]
    def sample(t, total):
        white = RNG.uniform(-1.0, 1.0)
        state[0] += 0.10 * (white - state[0])
        envelope = math.sin(math.pi * t / total) ** 1.4
        tremolo = 0.58 + 0.42 * math.sin(math.tau * 5.0 * t)
        formant = 0.10 * math.sin(math.tau * (185.0 + 16.0 * math.sin(t * 2.0)) * t)
        return (0.52 * (white - state[0]) + 0.28 * state[0] + formant) * envelope * tremolo
    return sample

def make_static():
    def sample(t, total):
        gates = ((0.10, 0.23), (0.42, 0.58), (0.86, 1.12), (1.37, 1.51), (1.68, 1.98))
        active = any(a <= t <= b for a, b in gates)
        if not active:
            return 0.0
        return RNG.uniform(-1.0, 1.0) * 0.45
    return sample

def make_breath():
    state = [0.0]
    def sample(t, total):
        white = RNG.uniform(-1.0, 1.0)
        state[0] += 0.035 * (white - state[0])
        envelope = math.sin(math.pi * t / total) ** 1.25
        rumble = 0.18 * math.sin(math.tau * 47.0 * t + 0.4 * math.sin(t * 3.0))
        return (state[0] * 0.55 + rumble) * envelope
    return sample

def make_footsteps():
    def sample(t, total):
        value = 0.0
        for start, pitch in ((0.26, 62.0), (1.04, 57.0), (1.88, 54.0)):
            q = t - start
            if 0 <= q < 0.42:
                value += (0.45 * math.sin(math.tau * pitch * q)
                          + 0.14 * math.sin(math.tau * pitch * 2.1 * q)) * math.exp(-q * 15.0)
                value += RNG.uniform(-0.07, 0.07) * math.exp(-q * 23.0)
        return value
    return sample

def make_sting():
    def sample(t, total):
        sweep = 118.0 + 410.0 * math.exp(-t * 2.3)
        phase = math.tau * (118.0 * t + 410.0 * (1.0 - math.exp(-t * 2.3)) / 2.3)
        envelope = math.sin(math.pi * t / total) ** 1.6
        tone = 0.38 * math.sin(phase) + 0.18 * math.sin(phase * 1.51 + 0.3)
        tone += 0.10 * math.sin(math.tau * 880.0 * t) * math.exp(-t * 2.0)
        return tone * envelope
    return sample

def main():
    render_ogg("music/watchful_presence.ogg", 22.0,
               make_drone(36.7, [(55.0,0.18),(82.4,0.13),(110.0,0.09),(164.8,0.06)],
                          0.035, 0.13, [(3.8,440.0),(9.6,329.6),(16.9,392.0)], 22.0))
    render_ogg("music/approaching_shadow.ogg", 19.0,
               make_drone(29.1, [(43.65,0.22),(65.4,0.16),(98.0,0.11),(146.8,0.07)],
                          0.11, 0.16, [(4.0,233.1),(10.5,277.2),(15.7,207.7)], 19.0))
    render_ogg("music/ritual_chamber.ogg", 23.0,
               make_drone(32.7, [(49.0,0.19),(73.4,0.14),(123.5,0.10),(185.0,0.06)],
                          0.045, 0.17, [(3.2,392.0),(8.8,261.6),(16.4,349.2)], 23.0))
    render_ogg("sfx/distant_whisper.ogg", 3.8, make_whisper())
    render_ogg("sfx/radio_static.ogg", 2.2, make_static())
    render_ogg("sfx/cold_breath.ogg", 3.2, make_breath())
    render_ogg("sfx/footsteps_behind.ogg", 2.6, make_footsteps())
    render_ogg("sfx/watcher_sting.ogg", 2.7, make_sting())
    print("Generated 3 original music tracks and 5 original sound effects.")

if __name__ == "__main__":
    main()
