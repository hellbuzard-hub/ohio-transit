# The car

- `model/`: the part files behind the 3D model "Self-powered container carrier", saved December 24, 2026. They are plain text. Sizes are in inches: x runs across the car, y along it, z up from the top of the rail. `main.asm.txt` lists the parts and how they move. The live model may be newer: https://claude.ai/artifact/8ux8TcXfhHUkUdVeD3tDtw
- `weigh.py`: counts the weight and center of gravity from those files. Needs `pip install shapely`.
- `views.svg` and `draw_views.py`: side and end view to scale.
- `build_steps.md`: the first draft of how to build one.

Not done yet: a frame strength test, a lock between cars, and a pickup for power from the track.
