# Interactive Demo

This folder contains the interactive version of the Art Gallery Problem visualizer. The demo lets you move polygon vertices, insert new vertices on edges, and watch the triangulation, guard placement, and visibility regions update live.

## Requirements

Install the project dependencies from the repository root:

```bash
pip install -r requirements.txt
```

## Run the Demo

From the repository root, launch the interactive demo with:

```bash
python demo/interactive_main.py
```

You can also run it from inside the `demo/` folder with:

```bash
python interactive_main.py
```

The script loads the sample polygon from `data/synthetic/polygon_20.json`.

## Controls

- Left click and drag a white vertex to move it.
- Right click near a black boundary edge to insert a new vertex.
- The triangulation and guard visibility overlay update automatically after each change.

## What the Demo Shows

- Triangulation of the polygon.
- Guard placement through the dual graph and 3-coloring approach.
- Exact visibility polygons rendered as translucent overlays.

## Demo Video

https://youtu.be/PZx1OLuc0eM
