# Game Overview

This project is a 3-day AI-assisted game jam build: a 2D top-down getaway driver game developed entirely in pure Python using Pygame. The player must escape police pursuit while balancing two linked resources:

- **Fuel** (controls speed and acceleration opportunities)
- **Stress** (reduces control stability and introduces input lag under pressure)

The core loop focuses on risk management: drive fast enough to evade cops, but avoid overextending fuel and stress into failure states.

# Milestones (3-Day Schedule)

## Day 1 (Pygame Window Setup, Delta Time implementation, Basic Movement)

- Set up project structure and core module layout.
- Initialize Pygame window, game loop, and event processing.
- Implement delta time-based updates for frame-rate independent movement.
- Build basic player movement, acceleration/deceleration, and steering handling.
- Add placeholder map bounds and collision stubs.
- Validate movement feel and input responsiveness.

## Day 2 (Stress Mechanics, Cop AI State Machines, Sprite Integration)

- Implement stress accumulation and recovery rules.
- Add stress-based control instability and configurable input lag.
- Create cop AI state machines (patrol, pursue, search/cooldown).
- Add spawning logic and escalating chase pressure.
- Integrate sprite assets for player, cops, and map props.
- Tune movement + AI interactions for stable gameplay pacing.

## Day 3 (UI, PyInstaller Executable Creation, Final Polish)

- Build HUD elements for fuel, stress, and chase status.
- Add feedback polish (audio cues, screen effects, impact feedback).
- Perform bug fixes and gameplay balancing pass.
- Package game into executable using PyInstaller.
- Run final smoke tests on executable output.
- Prepare final jam submission files and documentation.

# AI Tools Allocation

- **Cursor**: Python architecture guidance, Pygame gameplay logic, debugging, and iterative refactoring.
- **ChatGPT**: design support, balancing heuristics, documentation drafting, and feature prioritization.
- **Gemini AI**: generation of 2D sprite concepts and production-ready visual assets.
- **ElevenLabs**: siren/alert voice assets and processed audio snippets for atmosphere.
- **Soundraw**: background tension loops and chase-state music concepts.

# Task List & Architecture

- [ ] `main.py` (entry point, main loop, state transitions)
- [ ] `settings.py` (constants, screen settings, gameplay tuning values)
- [ ] `entities/player.py` (movement, fuel-linked speed behavior, input handling)
- [ ] `entities/cop.py` (cop movement and AI behavior hooks)
- [ ] `systems/stress_manager.py` (stress build-up/decay and gameplay penalties)
- [ ] `systems/fuel_manager.py` (fuel drain, refill rules, and fail conditions)
- [ ] `systems/input_lag.py` (stress-scaled input delay pipeline)
- [ ] `systems/spawner.py` (cop spawn pacing and escalation)
- [ ] `ui/hud.py` (fuel/stress/chase display)
- [ ] `audio/audio_manager.py` (engine, siren, and music layer control)
- [ ] `utils/timer.py` (delta time utilities and cooldown helpers)
- [ ] `assets/` integration pass (sprite/audio loading and validation)

