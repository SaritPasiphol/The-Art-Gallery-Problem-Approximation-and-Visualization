import json
import os
import sys
import math

project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src_path = os.path.join(project_root, "src")
if src_path not in sys.path:
    sys.path.insert(0, src_path)

import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np

# Import Triangulation Algorithms
from algorithms.baseline import ear_clipping_triangulation
from algorithms.proposed import sweepline_triangulation

# Import Visibility Algorithms
from algorithms.baseline_visibility import get_baseline_visibility
from algorithms.proposed_visibility import get_exact_visibility

# Import Custom Data Structure
from data_structures.dual_graph import DualGraph

class InteractiveGallery:
    def __init__(self, initial_points):
        self.points = list(initial_points)
        self.fig, self.ax = plt.subplots(figsize=(12, 8))
        self.fig.canvas.manager.set_window_title('Interactive Art Gallery Problem')
        
        # State variables for interaction
        self.dragging_idx = None
        self.epsilon = 5.0  # Click tolerance for grabbing a point
        
        # UI Setup
        self.fig.canvas.mpl_connect('button_press_event', self.on_press)
        self.fig.canvas.mpl_connect('button_release_event', self.on_release)
        self.fig.canvas.mpl_connect('motion_notify_event', self.on_motion)
        
        self.update_and_draw()

    def get_distance(self, p1, p2):
        return math.hypot(p1[0] - p2[0], p1[1] - p2[1])

    def get_closest_edge(self, click_p):
        """Spatial query to find which edge a user wants to split."""
        min_dist = float('inf')
        best_idx = -1
        
        for i in range(len(self.points)):
            p1 = np.array(self.points[i])
            p2 = np.array(self.points[(i + 1) % len(self.points)])
            p3 = np.array(click_p)
            
            # Distance from point to line segment
            l2 = np.sum((p1 - p2)**2)
            if l2 == 0:
                dist = self.get_distance(click_p, p1)
            else:
                t = max(0, min(1, np.dot(p3 - p1, p2 - p1) / l2))
                projection = p1 + t * (p2 - p1)
                dist = self.get_distance(click_p, projection)
                
            if dist < min_dist:
                min_dist = dist
                best_idx = i
                
        return best_idx, min_dist

    def on_press(self, event):
        if event.inaxes != self.ax: return
        click_p = (event.xdata, event.ydata)

        # Left Click: Grab a point to drag
        if event.button == 1: 
            min_dist = float('inf')
            best_idx = -1
            for i, p in enumerate(self.points):
                d = self.get_distance(click_p, p)
                if d < min_dist:
                    min_dist = d
                    best_idx = i
            
            if min_dist < self.epsilon:
                self.dragging_idx = best_idx

        # Right Click: Add a new vertex on the closest edge
        elif event.button == 3: 
            edge_idx, dist = self.get_closest_edge(click_p)
            if dist < self.epsilon * 2:
                # Insert the new point between edge_idx and edge_idx + 1
                self.points.insert(edge_idx + 1, list(click_p))
                self.update_and_draw()

    def on_motion(self, event):
        if self.dragging_idx is not None and event.inaxes == self.ax:
            # Update the point's position
            self.points[self.dragging_idx] = [event.xdata, event.ydata]
            self.update_and_draw()

    def on_release(self, event):
        self.dragging_idx = None

    def update_and_draw(self):
        """Re-calculates the geometry and updates the UI."""
        self.ax.clear()
        self.ax.set_title("Interactive Art Gallery (Drag points to move. Right-click edge to add point)")
        self.ax.set_aspect('equal')
        
        pts = np.array(self.points)
        polygon_line = np.vstack((pts, pts[0])) 
        
        # 1. Run Algorithms
        try:
            # We use baseline triangulation here as it's safe and fast for small interactive sizes
            triangles = ear_clipping_triangulation(self.points)
            
            # 2. Graph Adjacency List for 3-Coloring (Using our new Data Structure!)
            dual_graph = DualGraph(len(self.points), triangles)
            guards = dual_graph.get_minimum_guards()
            
            # 3. Exact Visibility
            exact_vis_polys = get_exact_visibility(self.points, guards)
            
            # --- Rendering ---
            # Generate stable colors for guards based on their index
            cmap = plt.get_cmap('Set1', max(3, len(self.points)))
            
            # Draw Exact Visibility Ray-Casts
            for g, v_poly in exact_vis_polys.items():
                if len(v_poly) > 2:
                    color = cmap(g % 9) # Modulo to cycle colors safely
                    self.ax.add_patch(patches.Polygon(v_poly, closed=True, facecolor=color, alpha=0.4))
            
            # Draw Triangulation (faint dashed lines)
            for t in triangles:
                if all(idx < len(pts) for idx in t):
                    triangle_pts = np.array([pts[t[0]], pts[t[1]], pts[t[2]], pts[t[0]]])
                    self.ax.plot(triangle_pts[:, 0], triangle_pts[:, 1], 'gray', linestyle=':', alpha=0.3)
                    
            # Draw Guards
            for g in guards:
                self.ax.scatter(pts[g, 0], pts[g, 1], color=cmap(g % 9), edgecolors='black', s=120, zorder=5)
                
        except Exception as e:
            # Catch self-intersections during drag and warn the user
            self.ax.text(0.5, 0.5, 'Self-Intersection Detected!\nFix the polygon.', 
                         transform=self.ax.transAxes, ha='center', color='red', fontsize=14, weight='bold')

        # Draw Polygon Boundary
        self.ax.plot(polygon_line[:, 0], polygon_line[:, 1], 'k-', linewidth=2)
        
        # Draw interactive vertex handles
        self.ax.scatter(pts[:, 0], pts[:, 1], c='white', edgecolors='black', s=50, zorder=4)
        
        self.fig.canvas.draw_idle()

if __name__ == "__main__":
    # Load the polygon_20.json for a good starting size
    filepath = os.path.join(project_root, "data", "synthetic", "polygon_20.json")
    
    try:
        with open(filepath, 'r') as f:
            points = json.load(f)
            
        print("Starting Interactive Gallery...")
        print(" - LEFT CLICK & DRAG a white vertex to move it.")
        print(" - RIGHT CLICK a black boundary line to add a new vertex.")
        
        # Start the app
        app = InteractiveGallery(points)
        plt.show()
        
    except FileNotFoundError:
        print(f"Error: Could not find {filepath}. Please check the path.")