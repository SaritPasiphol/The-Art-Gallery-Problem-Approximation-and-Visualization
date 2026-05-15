The Art Gallery Problem: Polygon Triangulation & Guard Visibility
Problem

The Art Gallery Problem is a classic challenge in computational geometry that involves finding the minimum number of guards required to observe the entire interior of a simple, non-intersecting polygon. This project implements the mathematical proof of Chvátal's Art Gallery Theorem, which guarantees that n/3 guards are sufficient for any simple polygon with n vertices.
Approach

    Baseline:

        Triangulation: O(n^2) Ear-Clipping algorithm.

        Visibility: Simple triangle-highlighting heuristic that identifies visible regions based on shared vertices.

    Proposed:

        Triangulation: O(n log n) Sweep-Line algorithm that partitions the polygon into monotone pieces before performing stack-based triangulation.

        Guard Placement: O(n) 3-Coloring algorithm using a custom Dual Graph adjacency list to ensure optimal placement.

        Visibility: Exact Ray-Casting algorithm for high-fidelity field-of-view rendering handling complex edge occlusions.

Results

    Speedup: ~885,400% improvement for n = 10,000 (Reduced runtime from 143,710.65 ms to 16.23 ms).

    Dataset: Synthetically generated simple polygons stored in JSON format, ranging from 8 to 100,000 vertices.

    Hardware/Environment: Tested on Intel(R) Core(TM) 5 120U with 16.0 GB RAM using Python in VSCode.

How to Run

pip install -r requirements.txt
python src/main.py

To run the interactive UI (Drag vertices with left-click, split edges with right-click):
python demo/interactive_main.py
