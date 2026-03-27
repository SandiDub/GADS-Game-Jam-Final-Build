# 2D Top-Down Getaway Driver (Python/Pygame)

## Project Overview

Passenger Panic is a 2D top-down arcarde like survival game prototype developed during a three day AI assisted game jam. The project dives into a unique player power inversion where they is a reactive getaway driver forced to compensate in an already out of control scenario with panicking passengers.

## Installation Instructions

### 1) Clone the repository

```bash
git clone https://github.com/SandiDub/GADS-Game-Jam-Final-Build.git
cd Prototyping
```

### 2) Environment Setup (create and activate a virtual environment to manage dependencies):

-> Windows (PowerShell):

```bash
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

-> macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3) Dependency Installation (Install required libraries):

```bash
pip install -r requirements.2.txt
```

### 4) Running the Game

```bash
python main.py
```

## Credits

- **Developer:** `Sandile Duba (ST10262263)`
- **Primary AI Collaborator: Cursor (LLM-assisted coding and context management)** ``
- **Asset Generation:** Leonardo AI, Gemnin AI, Meshy AI
- **Documentation:** ChatGPT, Gemini AI (Refinement and academic referencing)

## AI Tools Used
[Format: | AI Tool | Role | Generated / Assisted Output | Integration Detail |]

| Cursor | Python development assistant | Module scaffolding, gameplay loop structure, Pygame logic debugging, refactoring support | Suggestions were reviewed, tested, and adapted before integration |

| ChatGPT | Design + documentation assistant | Mechanic ideation, balancing prompts, architecture notes, README and planning drafts | Used for iteration support; final implementation decisions remained human-led |

| Leonardo AI | Visual generation tool | 2D car sprites, police vehicle concepts and prop concepts |

| Gemini AI | Visual generation tool | 2D car sprites, police vehicle variants, environment and prop concepts | Assets were curated, edited, and integrated into Pygame asset pipeline |

## AI Reflections

# Where did AI excel, and where did it mislead or limit you?
- AI served as a massive force multiplier for both rapid asset generation and foundational code scaffolding. It excelled at producing top-down, strictly 90-degree orthographic vehicle sprites that maintained my intended "Neon-Noir" aesthetic, a task that would have consumed the entire 72-hour jam if done manually. Furthermore, Cursor's ability to instantly scaffold state machines allowed me to get a playable square moving on screen within minutes. However, it severely misled me regarding performance optimization during the physics implementation. The AI initially suggested using dynamically calculated, nested Python for loops to achieve perfect pixel collision. Because Pygame is single-threaded, checking thousands of pixels every frame caused the framerate to tank to single digits whenever multiple Cop entities spawned. I was limited by the AI's "brute force" approach to problem-solving. To fix this, I had to step in, override the AI's logic, and architect a global ASSETS caching dictionary. By forcing the engine to preload, scale, and alpha-key the surfaces only once during the boot sequence, I restored a stable 60 FPS, proving that AI requires human oversight for performance-critical systems.

# How did AI alter your creative or technical process?
- Integrating AI completely shifted my development identity from a traditional "bottom-up programmer" to a "technical director and curator." Normally, I would spend the majority of a game jam wrestling with Pygame's vector math, delta-time calculations, and sprite rendering logic. By offloading that heavy lifting to Cursor, my technical process became entirely about rapid iteration and high-level systems design. Because the code was being written so quickly, my creative process shifted heavily toward "Game Feel" and balancing. For example, instead of struggling to write the collision logic, I spent my time fine-tuning the collide_rect_ratio. I was able to rapidly test and adjust the enemy hitboxes down to 0.55, creating a highly forgiving, claustrophobic experience that encourages high-risk "near-misses." Furthermore, AI altered my design approach by allowing me to quickly iterate on the "Chaos Curve" adjusting spawn rates and stress-degradation penalties in real-time. I spent less time typing syntax and significantly more time actually playing my game, feeling out the mechanics and tweaking the variables until the stress of the passenger perfectly translated into the control lag felt by the player. 

# What would you change about your collaboration with AI next time?
- I now know and realise that having a rigid context management strategy is cruial from the first day. As time went on the stuff the AI would give me would conflict with what was already generated and did not take previous context into as much regard as I had thought.

# Ethical considerations: Did your use of AI respect originality, transparency, and fair use?
- My use of AI strictly adhered to principles of originality and fair use by treating the LLM as a technical collaborator rather than an autonomous author. The core conceptual framework of the game—the "Power-Fantasy Inverse" where the player is a reactive getaway driver managing control degradation—is an entirely original human design. The AI did not generate the ideas or the emotional intent behind the stress mechanics; it merely provided the syntactical building blocks to execute my vision. Transparency was maintained throughout the project by utilizing a detailed refinements-changes.md file, which logged exactly where and how AI prompts were used to shape the code. Regarding fair use, while tools like Leonardo AI and Gemini were used to generate visual assets, these were heavily curated, cropped, and programmatically altered (via colorkeying and scaling) within the Pygame engine to fit a specific, cohesive aesthetic. The AI outputs were transformed into a new, unified interactive experience, ensuring the final product reflects a distinct, human-led creative direction rather than just a collage of raw, unedited generated data.

# Did you credit AI-generated assets appropriately?
- Yes, comprehensive attribution was a core requirement for this project. In the readme.md, I established a clear "Credits & AI Integration" section. I explicitly listed Cursor as the primary LLM for coding assistance and context management, and cited Leonardo AI and Gemini for the generation of the 2D orthographic vehicle sprites and environmental props. Furthermore, in the formal High Concept Document, I utilized proper Harvard (Anglia) referencing standards to cite both the software used for documentation (Canva) and the specific AI platforms used to generate the conceptual figures and asset placeholders. By maintaining a transparent paper trail of exactly which tools were used for which specific assets, I ensured the academic and professional integrity of the final Game Jam submission.

#Were there moments where relying on AI felt ethically questionable?
- There was a distinct moment during the visual asset generation phase that felt ethically ambiguous. When prompting for the 2D cop cars and the rusted getaway vehicle, the speed at which highly detailed, production-ready art was generated forced me to confront the "black box" nature of AI training models. Knowing that these image models are trained on millions of scraped artworks from uncompensated human artists made the process feel slightly exploitative, especially in a game jam environment that traditionally celebrates scrappy, hand-crafted art. There was a specific instance where an generated vehicle sprite looked uncomfortably close to an existing, copyrighted intellectual property. It created a moment of cognitive dissonance: I was claiming creative ownership over a game whose visual identity was synthesized from the uncredited labor of others. To mitigate this, I actively chose to prompt for highly stylized, generic silhouettes and relied heavily on engine-side lighting, neon UI overlays, and post-processing to give the game its own distinct identity, rather than relying solely on the raw AI outputs. 

# How can you ensure your future work with AI remains responsible and authentic?
- To ensure future authenticity, I will maintain a strict "Human-in-the-Loop" philosophy. AI must remain a co-pilot, not an autopilot. Authentic game design stems from human empathy—understanding how a specific mechanic will make a player feel. An AI can write a timer script, but only a human designer knows that tying that timer to a delayed steering input will induce the exact feeling of panic required for the game's core loop. Moving forward, I will ensure responsibility by treating AI code outputs not as finished products, but as rough drafts that must be audited, line-by-line, for performance and logic. For visual assets, I will restrict AI usage to conceptual ideation or use it to generate heavily modified placeholder art, eventually replacing it with bespoke human-made assets for commercial releases. Ultimately, responsible AI use means retaining total ownership of the creative vision and using generative tools solely to remove technical friction, never to replace the core design intent.

## AI Ethics Statement

The game was developed from an original concept for the Game Jam. Despite extensive use of AI such Cursor, Gemini, Meshy AI, Leonardo AI) it was all managed by myself ( the developer ) to ensure a cohesive output.

-TRANSPARENCY: All AI generated scripts by Cursor were audited before intergration into the main branch.

-ATTRIBUTION: AI is credited as the collaborator in the latter part of this document and assets generated are explicitly cited in the High Concept Document.
 
-AUTHENTICITY: Core mechanics such as the stressed based control degredation represent my original design which were intended to evoke specific emotions and responses which AI often fails to do. 