import numpy as np
import matplotlib.pyplot as plt
from scipy.spatial import Voronoi
import os

def generate_voronoi_city(output_path="generated_maps/python_voronoi.png"):
    if not os.path.exists("generated_maps"):
        os.makedirs("generated_maps")

    # 1. Generate Random Points
    n_points = 200
    points = np.random.rand(n_points, 2) * 20 # 20x20 grid

    # 2. Relax Points (Lloyd's Algorithm) - Makes it look organic but ordered
    for _ in range(3):
        vor = Voronoi(points)
        new_points = []
        for i in range(len(points)):
            region = vor.regions[vor.point_region[i]]
            if -1 in region or len(region) == 0:
                new_points.append(points[i])
                continue
            # Centroid of polygon
            poly = [vor.vertices[v] for v in region]
            centroid = np.mean(poly, axis=0)
            new_points.append(centroid)
        points = np.array(new_points)

    # 3. Compute Final Voronoi
    vor = Voronoi(points)

    # 4. Plot
    fig, ax = plt.subplots(figsize=(10, 10))
    ax.set_xlim(0, 20)
    ax.set_ylim(0, 20)
    ax.set_aspect('equal')
    ax.set_facecolor('#f4e4bc') # Parchment color

    # Draw Polygons (Districts/Houses)
    for region_idx in vor.regions:
        if -1 in region_idx or len(region_idx) == 0:
            continue
        polygon = [vor.vertices[i] for i in region_idx]
        ax.fill(*zip(*polygon), color='#c2b280', alpha=0.6, edgecolor='#5c5346', linewidth=2)

    # Draw "Roads" (Edges of Voronoi)
    # The edges are already drawn by edgecolor above, but we can thicken main roads
    # For now, simplistic view.

    # Title
    ax.text(10, 19, "Python Generated Village", fontsize=20, ha='center', color='#3b3127')
    
    # Save
    plt.savefig(output_path, bbox_inches='tight')
    plt.close()
    return output_path

if __name__ == "__main__":
    path = generate_voronoi_city()
    print(f"Generated: {path}")
