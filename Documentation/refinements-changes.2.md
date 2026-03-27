# Refinements & Changes Log

This document serves as a daily running record of design evolution, scope control, and AI-assisted workflow insights across the 3-day Game Jam.

---

## Day 1 - Engine & Architecture Lockdown

### Design Decisions
- **Decision:** Pivoted from a commercial game engine to a pure Python/Pygame architecture. 
- **Why:** This allows for deeper, granular collaboration with Cursor AI on core system logic (like the input lag/stress mechanic) without fighting engine-specific UI or overhead.
- **Risks:** Handling delta-time and collision math manually in Pygame can lead to physics bugs if the AI generates poor foundational code.

### Scope Shifts
- **Added:** Clear Python module boundaries for systems and entities (`entities/`, `systems/`, `utils/`).
- **Removed:** Engine-specific tooling and plugin dependencies.
- **Deferred:** Non-essential feature expansion beyond the core chase loop.
- **Why:** Increased delivery confidence for a polished, stable 3-day executable.

### AI Prompting Insights
- **What worked:** Constraint-driven architecture prompts in Cursor yielded highly stable, implementation-ready scaffolding.
- **What needed re-prompting:** Broad feature prompts initially produced over-scoped ideas that would have broken the 3-day limit. 
- **Outcomes:** A focused, testable roadmap centered strictly on stable movement and physics.

---

## Day 2 - Core Mechanics & AI Spawning

### Design Decisions
- **Decision:** Implemented the "Chaos Curve" spawner.
- **Why:** Needed the game difficulty to escalate dynamically. Tied the spawn rates of Cops and Civilians to a timer so the highway becomes increasingly congested the longer the player survives.
- **Risks:** Over-spawning could immediately crash the Pygame framerate.

### Scope Shifts
- **Added:** Stress-based input delay pipeline (`systems/input_lag.py`).
- **Removed:** Complex pathfinding for enemy AI. Opted for simple downward velocity matching to simulate a highway chase.

### AI Prompting Insights
- **What worked:** Using ChatGPT as a sounding board to calculate balanced mathematical thresholds for fuel drain vs. stress accumulation.
- **Outcomes:** The core loop is fully playable, but physics collisions feel "floaty" and assets are currently just placeholder rectangles. 

---

## Day 3 - Final Polish, Physics Overhaul & AI Assets

### Design Decisions & Physics Overhauls
- **Hitbox Calibration (The "Claustrophobia Effect"):** Scaled all global entity hitboxes up by roughly 10-15% while shrinking their actual collision rects (`collide_rect_ratio(0.55)`). This creates a "zoomed-in" perspective, restricting navigable screen space while allowing for highly forgiving, arcade-style "near misses."
- **Collision Penalty Pivot:** Completely removed the stress-spike penalty upon colliding with obstacles. Playtesting revealed that the immediate loss of momentum (dead stop) was already a severe enough punishment.
- **Framerate Optimization:** Refactored the engine to include a global `ASSETS` dictionary, preloading all images and executing heavy pixel-scanning (alpha keying) once at startup to maintain 60 FPS.

### AI Asset Generation Strategy
- **The Perspective Problem:** Standard AI image generators struggled to produce perfectly flat 2D sprites, frequently introducing unwanted 3D perspective distortion (e.g., rendering UI elements on tables).
- **The Solution:** Pivoted to enforcing strict mathematical constraints in prompts (e.g., "strict 90-degree orthographic projection", pure `#00FF00` chroma-green backgrounds). Assets were then programmatically keyed out in Pygame using `.set_colorkey()`.

### AI Prompting Insights
- **What worked:** Providing Cursor with absolute file paths and dragging/dropping the AI-generated images directly into the chat allowed the LLM's vision model to write highly accurate dynamic UI cropping logic (`pygame.Rect` subsurface cropping) for the Fuel and Stress bars.
- **Final Outcomes:** A mechanically complete, visually cohesive prototype packaged successfully into a standalone `.exe` using Pyinstaller.