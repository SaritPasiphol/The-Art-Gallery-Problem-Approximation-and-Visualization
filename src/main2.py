import json
import time
import os
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np

# Import Triangulation Algorithms (Speed Track)
from algorithms.baseline import ear_clipping_triangulation
from algorithms.proposed import sweepline_triangulation

# Import Visibility Algorithms (Accuracy/Quality Track)
from algorithms.baseline_visibility import get_baseline_visibility
from algorithms.proposed_visibility import get_exact_visibility

# Import Custom Data Structure
from data_structures.dual_graph import DualGraph


def load_polygon(filepath):
    """Loads polygon coordinates from a JSON file."""
    with open(filepath, 'r') as f:
        return json.load(f)

def visualize_comparison(points, triangles, guards, baseline_vis, exact_vis_polys, title="Visibility Comparison", save_path=None):
    """Renders side-by-side comparison with distinct colors for each guard."""
    pts = np.array(points)
    polygon_line = np.vstack((pts, pts[0])) 

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 7))
    fig.suptitle(title, fontsize=16)

    # Use the non-deprecated colormap fetching method
    cmap = plt.get_cmap('Set1', max(3, len(guards)))
    guard_colors = {g: cmap(i) for i, g in enumerate(guards)}

    # --- AXIS 1: BASELINE (Triangulation Highlight) ---
    ax1.set_title("Baseline: Triangulation Highlight")
    ax1.plot(polygon_line[:, 0], polygon_line[:, 1], 'k-', linewidth=2)
    
    for t in triangles:
        if all(idx < len(pts) for idx in t):
            triangle_pts = np.array([pts[t[0]], pts[t[1]], pts[t[2]], pts[t[0]]])
            ax1.plot(triangle_pts[:, 0], triangle_pts[:, 1], 'gray', linestyle=':', alpha=0.3)
            
    for g, t_list in baseline_vis.items():
        color = guard_colors[g]
        for t in t_list:
            if all(idx < len(pts) for idx in t):
                triangle_pts = np.array([pts[t[0]], pts[t[1]], pts[t[2]]])
                ax1.add_patch(patches.Polygon(triangle_pts, closed=True, facecolor=color, alpha=0.5))

    # --- AXIS 2: PROPOSED (Exact Ray-Casting) ---
    ax2.set_title("Proposed: Exact Ray-Casted Visibility")
    ax2.plot(polygon_line[:, 0], polygon_line[:, 1], 'k-', linewidth=2)
    
    for g, v_poly in exact_vis_polys.items():
        color = guard_colors[g]
        if len(v_poly) > 2:
            ax2.add_patch(patches.Polygon(v_poly, closed=True, facecolor=color, alpha=0.5))
            
    for g in guards:
        color = guard_colors[g]
        ax1.scatter(pts[g, 0], pts[g, 1], color=color, edgecolors='black', s=100, zorder=5)
        ax2.scatter(pts[g, 0], pts[g, 1], color=color, edgecolors='black', s=100, zorder=5)

    ax1.axis('equal')
    ax2.axis('equal')
    plt.tight_layout()
    
    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"--> Saved visualization to: {save_path}")
        plt.close(fig)
    else:
        plt.show()

def plot_runtime_comparison(results_data, save_path):
    """Generates a log-log plot comparing the runtimes of the algorithms."""
    n_vals = results_data['n']
    base_tri = results_data['baseline_tri']
    prop_tri = results_data['proposed_tri']
    placement = results_data['placement']

    plt.figure(figsize=(10, 6))
    
    # Filter out None values for baseline (skipped for 100k)
    valid_base_n = [n for n, b in zip(n_vals, base_tri) if b is not None]
    valid_base_t = [b for b in base_tri if b is not None]
    
    # Ensure there are no 0 ms times (which break log-log plots). 
    # If 0, clip to a small threshold like 0.1 ms.
    valid_base_t = [max(0.1, t) for t in valid_base_t]
    prop_tri = [max(0.1, t) for t in prop_tri]
    placement = [max(0.1, t) for t in placement]

    plt.plot(valid_base_n, valid_base_t, marker='o', color='red', linestyle='--', linewidth=2, label='Baseline Triangulation $O(n^2)$')
    plt.plot(n_vals, prop_tri, marker='s', color='blue', linewidth=2, label='Proposed Triangulation $O(n \log n)$')
    plt.plot(n_vals, placement, marker='^', color='green', linewidth=2, label='Guard Placement (3-Coloring)')
    
    plt.xscale('log')
    plt.yscale('log')
    plt.xlabel('Number of Vertices (n) - Log Scale', fontsize=12)
    plt.ylabel('Runtime (ms) - Log Scale', fontsize=12)
    plt.title('Algorithm Runtime Scaling Comparison', fontsize=14, fontweight='bold')
    
    plt.legend(fontsize=11)
    plt.grid(True, which="both", ls="--", alpha=0.5)
    
    plt.savefig(save_path, dpi=300, bbox_inches='tight')
    print(f"\n--> Saved runtime comparison graph to: {save_path}")
    plt.close()

if __name__ == "__main__":
    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    data_dir = os.path.join(project_root, "data", "synthetic")
    
    results_dir = os.path.join(project_root, "results")
    os.makedirs(results_dir, exist_ok=True)
    
    test_files = ["polygon_small.json", "polygon_20.json", "polygon_80.json", "polygon_200.json", "polygon_1000.json", "polygon_10000.json", "polygon_100000.json"] 
    
    # --- ADDED: Dictionary to track runtimes across iterations ---
    performance_metrics = {
        'n': [],
        'baseline_tri': [],
        'proposed_tri': [],
        'placement': []
    }
    
    for filename in test_files:
        filepath = os.path.join(data_dir, filename)
        if not os.path.exists(filepath):
            print(f"File not found: {filepath}")
            continue
            
        points = load_polygon(filepath)
        num_points = len(points)
        print(f"\n========================================")
        print(f" Processing {filename} ({num_points} vertices)")
        print(f"========================================")
        
        # Track n
        performance_metrics['n'].append(num_points)
        
        # ---------------------------------------------------------
        # 1. SPEED TEST: Triangulation
        # ---------------------------------------------------------
        active_triangles = []
        base_runtime = None
        
        if num_points < 100000:
            start_time = time.time()
            triangles_baseline = ear_clipping_triangulation(points)
            base_runtime = (time.time() - start_time) * 1000
            print(f"[Speed] Baseline Triangulation Time: {base_runtime:.2f} ms")
            active_triangles = triangles_baseline 
        else:
            print(f"[Speed] Baseline Triangulation Skipped (n >= 1e5)")
            
        performance_metrics['baseline_tri'].append(base_runtime)
            
        start_time = time.time()
        triangles_proposed = sweepline_triangulation(points)
        prop_runtime = (time.time() - start_time) * 1000
        print(f"[Speed] Proposed Triangulation Time: {prop_runtime:.2f} ms")
        
        performance_metrics['proposed_tri'].append(prop_runtime)
        
        if num_points >= 100000:
            active_triangles = triangles_proposed

        # ---------------------------------------------------------
        # 2. GUARD PLACEMENT (Using our new Data Structure!)
        # ---------------------------------------------------------
        start_time = time.time()
        dual_graph = DualGraph(num_points, active_triangles)
        guards = dual_graph.get_minimum_guards()
        place_runtime = (time.time() - start_time) * 1000
        print(f"[Placement] Placed {len(guards)} guards using 3-Coloring. Time: {place_runtime:.2f} ms")
        
        performance_metrics['placement'].append(place_runtime)

        # ---------------------------------------------------------
        # 3. VISIBILITY & VISUALIZATION (Only for n < 1000)
        # ---------------------------------------------------------
        if num_points < 1000:
            print("\n[Visibility Track] n < 1000, calculating exact visibility and visualizing...")
            
            start_time = time.time()
            baseline_vis = get_baseline_visibility(active_triangles, guards)
            base_vis_runtime = (time.time() - start_time) * 1000
            print(f"   Baseline Visibility Runtime: {base_vis_runtime:.2f} ms")
            
            start_time = time.time()
            exact_vis_polys = get_exact_visibility(points, guards)
            prop_vis_runtime = (time.time() - start_time) * 1000
            print(f"   Proposed Visibility Runtime: {prop_vis_runtime:.2f} ms")
            
            safe_filename = filename.replace(".json", "")
            save_path = os.path.join(results_dir, f"visibility_{safe_filename}.png")
            visualize_comparison(
                points, active_triangles, guards, baseline_vis, exact_vis_polys, 
                title=f"Visibility Evaluation ({num_points} vertices)",
                save_path=save_path
            )
        else:
            print("\n[Visibility Track] Skipped visibility calculation and visualization (n >= 1000).")

    # --- ADDED: Plot and save the final runtime comparison graph ---
    graph_save_path = os.path.join(results_dir, "runtime_scaling_comparison.png")
    plot_runtime_comparison(performance_metrics, graph_save_path)