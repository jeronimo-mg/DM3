import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import json
import os
import uuid
import random
import numpy as np

class MapPlotter:
    def __init__(self, output_dir="generated_maps"):
        self.output_dir = output_dir
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def generate_map(self, map_data: dict, background_image_path: str = None) -> str:
        grid_w = map_data.get("grid_width", 20)
        grid_h = map_data.get("grid_height", 20)
        title = map_data.get("title", "Unknown Location")
        
        scale_unit = map_data.get("scale_unit", "ft")
        scale_value = map_data.get("scale_value", 5) 

        fig, ax = plt.subplots(figsize=(10, 10))
        ax.set_xlim(0, grid_w)
        ax.set_ylim(0, grid_h)
        ax.set_aspect('equal')
        
        # Background Layer
        if background_image_path and os.path.exists(background_image_path):
             import matplotlib.image as mpimg
             # Load image
             img = mpimg.imread(background_image_path)
             # Draw image mapped to grid
             ax.imshow(img, extent=[0, grid_w, 0, grid_h], aspect='auto', zorder=0)
        else:
             ax.set_facecolor('#2b2b2b') 

        # Draw Zones (Optional Overlay)
        for zone in map_data.get("zones", []):
            x, y, w, h = zone["x"], zone["y"], zone["w"], zone["h"]
            z_type = zone.get("type", "generic")
            if z_type == "forest":
                rect = patches.Rectangle((x, y), w, h, linewidth=0, facecolor="#1e3f1e", alpha=0.6, zorder=1)
                ax.add_patch(rect)
                num_trees = int(w * h * 0.5)
                for _ in range(num_trees):
                    tx = x + random.random() * w
                    ty = y + random.random() * h
                    circle = patches.Circle((tx, ty), radius=0.3, facecolor="#0f2b0f", alpha=0.8, zorder=1.1)
                    ax.add_patch(circle)
            elif z_type == "water":
                 rect = patches.Rectangle((x, y), w, h, linewidth=0, facecolor="#4444ff", alpha=0.4, zorder=1)
                 ax.add_patch(rect)
            else:
                color = zone.get("color", "#444444")
                rect = patches.Rectangle((x, y), w, h, linewidth=1, facecolor=color, alpha=0.5, zorder=1)
                ax.add_patch(rect)

        # Draw Grid
        for x in range(grid_w + 1):
            ax.axvline(x, color='#444444', linestyle='-', linewidth=0.3, zorder=1.5)
        for y in range(grid_h + 1):
            ax.axhline(y, color='#444444', linestyle='-', linewidth=0.3, zorder=1.5)

        # Draw Rivers (New)
        for river in map_data.get("rivers", []):
            # Points list? Or just start/end? Let's use start/end for simplicity, maybe multiple segments
            x1, y1, x2, y2 = river["x1"], river["y1"], river["x2"], river["y2"]
            width = river.get("width", 2)
            # Draw blue irregular line
            # Bezier curve logic is complex without scipy, use straight line for MVP
            ax.plot([x1, x2], [y1, y2], color='#55aaff', linewidth=5 * width, alpha=0.7, solid_capstyle='round', zorder=1.6)

        # Draw Corridors (Roads)
        for corr in map_data.get("corridors", []):
            x1, y1, x2, y2 = corr["x1"], corr["y1"], corr["x2"], corr["y2"]
            width = corr.get("width", 1)
            # Regional roads might be thinner relative to grid if huge scale, but let's keep visual weight
            ax.plot([x1 + 0.5, x2 + 0.5], [y1 + 0.5, y2 + 0.5], color='#d4d4d4', linewidth=10 * width, solid_capstyle='round', zorder=2)
            
            label = corr.get("label")
            if label:
                mx, my = (x1 + x2)/2 + 0.5, (y1 + y2)/2 + 0.5
                ax.text(mx, my, label, ha='center', va='center', fontsize=8, color='#333', weight='bold', bbox=dict(facecolor='white', alpha=0.7, edgecolor='none', boxstyle='round,pad=0.2'), zorder=2.5)

        # Draw Rooms
        for room in map_data.get("rooms", []):
            x, y, w, h = room["x"], room["y"], room["w"], room["h"]
            label = room.get("label", "")
            r_type = room.get("type", "room") 
            
            if r_type == "city" or r_type == "village":
                 cx, cy = x + w/2, y + h/2
                 self._draw_house_icon(ax, cx, cy, 1.5, "#d4d4d4", zorder=3)
                 self._draw_house_icon(ax, cx - 1, cy - 1, 1.0, "#a0a0a0", zorder=2.9)
                 self._draw_house_icon(ax, cx + 1, cy - 0.5, 1.0, "#a0a0a0", zorder=2.9)
            elif r_type == "ruins":
                 color = "#777"
                 rect1 = patches.Rectangle((x + 0.2*w, y + 0.2*h), 0.2*w, 0.5*h, color=color, zorder=2)
                 ax.add_patch(rect1)
                 rect2 = patches.Rectangle((x + 0.6*w, y+0.1*h), 0.2*w, 0.3*h, color=color, zorder=2)
                 ax.add_patch(rect2)
                 rect3 = patches.Rectangle((x + 0.5*w, y + 0.6*h), 0.3*w, 0.1*h, color=color, angle=15, zorder=2)
                 ax.add_patch(rect3)
            else:
                 rect = patches.Rectangle((x, y), w, h, linewidth=2, edgecolor='#ffffff', facecolor='#d4d4d4', zorder=2)
                 ax.add_patch(rect)

            if label:
                # Label offset to avoid covering icon?
                ly = y - 1 if r_type in ["city", "village"] else y + h/2
                ax.text(x + w/2, ly, label, ha='center', va='center', fontsize=9, color='black', zorder=4, fontweight='bold', bbox=dict(facecolor='white', alpha=0.7, edgecolor='none', boxstyle='round,pad=0.2'))

        # Draw Icons
        for icon in map_data.get("icons", []):
             self._draw_icon_element(ax, icon)

        # Visual Elements
        # Compass Top-LEFT (2, h-3) to avoid Top-Right confusion
        self._draw_compass(ax, 3, grid_h - 3)
        self._draw_scale(ax, grid_w, scale_value, scale_unit)

        plt.title(title, color='white', fontsize=16, pad=20)
        ax.set_xticks([])
        ax.set_yticks([])

        filename = f"map_{uuid.uuid4().hex[:8]}.png"
        filepath = os.path.join(self.output_dir, filename)
        plt.savefig(filepath, bbox_inches='tight', dpi=100, facecolor='#2b2b2b')
        plt.close(fig)
        return filename

    def _draw_house_icon(self, ax, x, y, size, color, zorder):
        w, h = size, size * 0.8
        rect = patches.Rectangle((x - w/2, y - h/2), w, h, facecolor=color, zorder=zorder)
        ax.add_patch(rect)
        roof_h = size * 0.5
        roof_x = [x - w/2, x, x + w/2]
        roof_y = [y + h/2, y + h/2 + roof_h, y + h/2]
        roof = patches.Polygon(np.column_stack((roof_x, roof_y)), facecolor="#8b4513", zorder=zorder)
        ax.add_patch(roof)

    def _draw_icon_element(self, ax, icon):
        x, y = icon["x"], icon["y"]
        i_type = icon.get("type", "generic")
        color = icon.get("color", "red")
        
        if i_type == "footprints":
            for i in range(3):
                ox = x + (i * 0.3)
                oy = y + (i * 0.2)
                foot = patches.Ellipse((ox, oy), width=0.2, height=0.3, angle=30, color=color, zorder=3)
                ax.add_patch(foot)
        elif i_type == "marker":
             circle = patches.Circle((x + 0.5, y + 0.5), radius=0.4, color=color, zorder=3)
             ax.add_patch(circle)
             ax.text(x + 0.5, y + 0.5, "!", color="white", ha="center", va="center", fontweight="bold", zorder=4)

    def _draw_compass(self, ax, cx, cy):
        radius = 1.6
        # Move it slightly down/right if needed
        # Just use cx cy passed
        
        circle = patches.Circle((cx, cy), radius=radius, facecolor="#222", edgecolor="white", linewidth=2, zorder=5)
        ax.add_patch(circle)
        ax.text(cx, cy + radius - 0.4, "N", ha="center", va="top", color="white", fontweight="bold", zorder=6)
        ax.text(cx, cy - radius + 0.4, "S", ha="center", va="bottom", color="white", fontweight="bold", zorder=6)
        ax.text(cx + radius - 0.4, cy, "E", ha="right", va="center", color="white", fontweight="bold", zorder=6)
        ax.text(cx - radius + 0.4, cy, "W", ha="left", va="center", color="white", fontweight="bold", zorder=6)

    def _draw_scale(self, ax, w, val, unit):
        sx, sy = w - 4, 1
        length = 2 
        ax.plot([sx, sx + length], [sy, sy], color="white", linewidth=3, zorder=5)
        ax.plot([sx, sx], [sy - 0.2, sy + 0.2], color="white", linewidth=2, zorder=5)
        ax.plot([sx + length, sx + length], [sy - 0.2, sy + 0.2], color="white", linewidth=2, zorder=5)
        total_val = val * length
        ax.text(sx + length/2, sy + 0.5, f"{total_val} {unit}", ha="center", va="bottom", color="white", fontweight="bold", zorder=5)

if __name__ == "__main__":
    test_data = {
        "title": "Floresta e Rio (Teste)",
        "grid_width": 20,
        "grid_height": 20,
        "scale_unit": "km",
        "scale_value": 2,
        "zones": [ {"type": "forest", "x": 0, "y": 0, "w": 20, "h": 20} ],
        "rivers": [ {"x1": 0, "y1": 10, "x2": 20, "y2": 8, "width": 1} ],
        "rooms": [ {"type": "village", "x": 15, "y": 15, "w": 3, "h": 2, "label": "Vila"} ]
    }
    plotter = MapPlotter(output_dir=".")
    print(plotter.generate_map(test_data))
