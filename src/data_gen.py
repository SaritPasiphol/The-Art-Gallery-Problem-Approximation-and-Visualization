import numpy as np
import json
import os

def generate_star_polygon(num_points, radius_min=10, radius_max=100):
    """Generates a random non-intersecting (star-shaped) polygon."""
    # Generate random angles and sort them to prevent intersections
    angles = np.sort(np.random.uniform(0, 2 * np.pi, num_points))
    
    # Generate random radii
    radii = np.random.uniform(radius_min, radius_max, num_points)
    
    # Convert polar to Cartesian coordinates
    x = radii * np.cos(angles)
    y = radii * np.sin(angles)
    
    # Return as list of [x, y] coordinates
    return np.column_stack((x, y)).tolist()

def save_polygon(points, filename):
    os.makedirs(os.path.dirname(filename), exist_ok=True)
    with open(filename, 'w') as f:
        json.dump(points, f)
    print(f"Saved {len(points)} vertices to {filename}")

if __name__ == "__main__":
    # Project requirement: test with sizes 1k, 10k, 100k
    sizes = [20, 80, 200, 1000, 10000, 100000]
    
    for size in sizes:
        print(f"Generating polygon with {size} vertices...")
        polygon = generate_star_polygon(size)
        # Build an absolute path relative to this script's location so files
        # go into the project's data/synthetic directory regardless of CWD.
        script_dir = os.path.dirname(__file__)
        filepath = os.path.abspath(os.path.join(
            script_dir, "..", "data", "synthetic", f"polygon_{size}.json"
        ))
        save_polygon(polygon, filepath)