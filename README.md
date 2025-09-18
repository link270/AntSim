# AntSim Foundation

A minimal yet extensible pygame application that renders a grid-based ant colony simulation. The current build focuses on establishing a modular structure, user interface, and interaction scaffolding so future behaviors can be plugged in quickly.

## Features
- Grid-based world where each entity occupies a single cell (drawn as a pixel block).
- Heads-up display with simulation statistics and buttons to pause/resume, adjust speed, cycle cursor modes, and reset simulated time.
- Toggleable debug overlay (press F3) to enable a white grid and highlight ant-occupied cells for troubleshooting.
- On-screen legend showing terrain tiles and ant roles with their current colours.\n- Colony manager orchestrates role switching and aging framework for queen directives.
- Tool-based cursor modes for adding ants, food, or dirt and removing dirt.
- Escape-key overlay menu with resume, settings placeholder, and quit actions.
- Modular packages for configuration, core simulation logic, input handling, and UI components.
- Persistent `settings.json` file for GUI-controlled options and world-generation hooks (e.g., dirt depth, future seed usage).

## Getting Started
1. Create a virtual environment (optional but recommended):
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # Windows PowerShell: .venv\Scripts\Activate.ps1
   ```
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Launch the simulation:
   ```bash
   python main.py
   ```

## Testing
Run the automated checks with:
```bash
python -m pytest
```

## Configuration
Runtime settings are stored in `settings.json`. The application loads this file at startup, applies the values, and saves changes whenever you use the in-app controls (pause, speed adjustments, cursor mode changes). Values currently tracked:
- `simulation.speed_index` and `simulation.paused` preserve time controls.
- `world.dirt_rows` determines how thick the starting dirt layer is.
- `world.seed` is reserved for future world generation logic.
- `cursor.mode` remembers the active tool between sessions.
- `render.ant_speed_cells_per_second` controls how quickly ant sprites interpolate between grid cells.
- `debug.show_grid_overlay` and `debug.highlight_ant_cells` toggle visualization helpers.

Feel free to expand this file with additional knobs; unknown keys are preserved when the app saves.

## Next Steps
- Implement ant movement and behavior logic inside `antsim/core/simulation.py`.
- Expand entity handling (food properties, dirt generation) using the hooks in `antsim/core/world.py`.
- Flesh out the settings menu (`antsim/ui/menu.py`) to expose configurable parameters at runtime.
- Introduce persistence or scenario loading once world generation becomes more complex.


