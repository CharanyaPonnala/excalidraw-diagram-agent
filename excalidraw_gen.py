"""
Builds a valid .excalidraw file (the JSON format Excalidraw's app can
import and edit) from a simple node/edge graph.

Each node becomes a rounded rectangle with a bound text label (moves and
resizes together in the editor). Each edge becomes an arrow with real
startBinding/endBinding, so dragging a box in Excalidraw keeps the arrows
attached -- not just static lines.
"""
import random
import time
import uuid
from layout import compute_layout

COLORS = ["#1971c2", "#e8590c", "#2f9e44", "#9c36b6", "#f08c00"]


def _new_id():
    return uuid.uuid4().hex[:16]


def _seed():
    return random.randint(1, 2 ** 31 - 1)


def _rectangle(node_id, x, y, width, height, color, text_id):
    return {
        "id": node_id,
        "type": "rectangle",
        "x": x,
        "y": y,
        "width": width,
        "height": height,
        "angle": 0,
        "strokeColor": color,
        "backgroundColor": color,
        "fillStyle": "hachure",
        "strokeWidth": 2,
        "strokeStyle": "solid",
        "roughness": 1,
        "opacity": 100,
        "groupIds": [],
        "frameId": None,
        "roundness": {"type": 3},
        "seed": _seed(),
        "version": 1,
        "versionNonce": _seed(),
        "isDeleted": False,
        "boundElements": [{"id": text_id, "type": "text"}],
        "updated": int(time.time() * 1000),
        "link": None,
        "locked": False,
    }


def _text(text_id, container_id, label, box_x, box_y, box_width, box_height):
    font_size = 16
    return {
        "id": text_id,
        "type": "text",
        "x": box_x + 12,
        "y": box_y + box_height / 2 - font_size / 2,
        "width": box_width - 24,
        "height": font_size * 1.25,
        "angle": 0,
        "strokeColor": "#1e1e1e",
        "backgroundColor": "transparent",
        "fillStyle": "hachure",
        "strokeWidth": 1,
        "strokeStyle": "solid",
        "roughness": 1,
        "opacity": 100,
        "groupIds": [],
        "frameId": None,
        "roundness": None,
        "seed": _seed(),
        "version": 1,
        "versionNonce": _seed(),
        "isDeleted": False,
        "boundElements": None,
        "updated": int(time.time() * 1000),
        "link": None,
        "locked": False,
        "text": label,
        "fontSize": font_size,
        "fontFamily": 1,
        "textAlign": "center",
        "verticalAlign": "middle",
        "containerId": container_id,
        "originalText": label,
        "lineHeight": 1.25,
        "baseline": font_size * 0.85,
    }


def _arrow(from_id, to_id, from_box, to_box, label=None):
    arrow_id = _new_id()
    start_x = from_box["x"] + from_box["width"]
    start_y = from_box["y"] + from_box["height"] / 2
    end_x = to_box["x"]
    end_y = to_box["y"] + to_box["height"] / 2

    dx = end_x - start_x
    dy = end_y - start_y

    element = {
        "id": arrow_id,
        "type": "arrow",
        "x": start_x,
        "y": start_y,
        "width": abs(dx),
        "height": abs(dy),
        "angle": 0,
        "strokeColor": "#1e1e1e",
        "backgroundColor": "transparent",
        "fillStyle": "hachure",
        "strokeWidth": 2,
        "strokeStyle": "solid",
        "roughness": 1,
        "opacity": 100,
        "groupIds": [],
        "frameId": None,
        "roundness": {"type": 2},
        "seed": _seed(),
        "version": 1,
        "versionNonce": _seed(),
        "isDeleted": False,
        "boundElements": None,
        "updated": int(time.time() * 1000),
        "link": None,
        "locked": False,
        "points": [[0, 0], [dx, dy]],
        "lastCommittedPoint": None,
        "startBinding": {"elementId": from_id, "focus": 0, "gap": 6},
        "endBinding": {"elementId": to_id, "focus": 0, "gap": 6},
        "startArrowhead": None,
        "endArrowhead": "arrow",
    }
    return element


def build_excalidraw_file(title, nodes, edges):
    positions = compute_layout(nodes, edges)
    elements = []

    for i, n in enumerate(nodes):
        rect_id = n["id"]
        text_id = _new_id()
        box = positions[rect_id]
        color = COLORS[i % len(COLORS)]
        elements.append(_rectangle(rect_id, box["x"], box["y"], box["width"], box["height"], color, text_id))
        elements.append(_text(text_id, rect_id, n["label"], box["x"], box["y"], box["width"], box["height"]))

    for e in edges:
        if e["from"] not in positions or e["to"] not in positions:
            continue  # skip edges referencing unknown nodes rather than crashing
        elements.append(_arrow(e["from"], e["to"], positions[e["from"]], positions[e["to"]], e.get("label")))

    return {
        "type": "excalidraw",
        "version": 2,
        "source": "https://excalidraw.com",
        "elements": elements,
        "appState": {
            "gridSize": None,
            "viewBackgroundColor": "#ffffff",
        },
        "files": {},
    }
