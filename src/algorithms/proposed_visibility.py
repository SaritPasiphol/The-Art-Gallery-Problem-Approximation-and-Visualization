# algorithms/proposed_visibility.py
import math
from matplotlib.path import Path

def get_line_intersection(p0, p1, p2, p3):
    s1_x, s1_y = p1[0] - p0[0], p1[1] - p0[1]
    s2_x, s2_y = p3[0] - p2[0], p3[1] - p2[1]

    denom = (-s2_x * s1_y + s1_x * s2_y)
    if abs(denom) < 1e-8:
        return None, float('inf')

    s_numer = -s1_y * (p0[0] - p2[0]) + s1_x * (p0[1] - p2[1])
    t_numer =  s2_x * (p0[1] - p2[1]) - s2_y * (p0[0] - p2[0])
    
    s = s_numer / denom
    t = t_numer / denom

    # Relaxed s tolerance (-1e-4 to 1.0001) prevents missing walls 
    # when a ray grazes an exact mathematical corner.
    if t > 1e-5 and -1e-4 <= s <= 1.0001:
        ix = p0[0] + (t * s1_x)
        iy = p0[1] + (t * s1_y)
        return (ix, iy), t

    return None, float('inf')

def compute_visibility_polygon(points, guard_idx):
    guard = points[guard_idx]
    n = len(points)
    
    # Use matplotlib's robust Path object for point-in-polygon checks
    poly_path = Path(points) 
    
    angles = []
    for i, p in enumerate(points):
        if i == guard_idx:
            continue
        angle = math.atan2(p[1] - guard[1], p[0] - guard[0])
        angles.extend([angle - 0.00001, angle, angle + 0.00001])
        
    intersect_points = []
    
    for angle in angles:
        ray_dx, ray_dy = math.cos(angle), math.sin(angle)
        ray_end = (guard[0] + ray_dx * 10000, guard[1] + ray_dy * 10000) 
        
        closest_intersect = None
        min_t = float('inf')
        
        for i in range(n):
            edge_start = points[i]
            edge_end = points[(i + 1) % n]
            
            intersect, t = get_line_intersection(guard, ray_end, edge_start, edge_end)
            if intersect and t < min_t:
                min_t = t
                closest_intersect = intersect
                
        if closest_intersect:
            # INSTEAD OF MIDPOINT: Check a point just a tiny bit ahead of the guard.
            # This ensures we know immediately if the ray shot into a wall/exterior space.
            dist = min(1e-3, min_t / 2.0)
            test_px = guard[0] + ray_dx * dist
            test_py = guard[1] + ray_dy * dist
            
            if poly_path.contains_point((test_px, test_py)):
                intersect_points.append((angle, closest_intersect))
            else:
                # The ray immediately shot outside the polygon walls
                intersect_points.append((angle, guard))
        else:
            # Fallback if floating point completely fails to find an intersection
            intersect_points.append((angle, guard))
            
    intersect_points.sort(key=lambda x: x[0])
    
    visibility_poly = []
    for _, pt in intersect_points:
        if not visibility_poly or (abs(visibility_poly[-1][0]-pt[0]) > 1e-5 or abs(visibility_poly[-1][1]-pt[1]) > 1e-5):
            visibility_poly.append(pt)
            
    return visibility_poly

def get_exact_visibility(points, guards):
    """Calculates visibility polygons mapping guard_idx -> polygon."""
    return {g: compute_visibility_polygon(points, g) for g in guards}