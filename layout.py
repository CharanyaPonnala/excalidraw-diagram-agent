"""
Simple layered graph layout -- no external graph library needed.

Assigns each node a "layer" (its longest distance from a root node with no
incoming edges), then positions nodes left-to-right by layer and stacked
vertically within a layer. Good enough for the kind of system diagrams
this tool draws (client -> gateway -> services -> database), not meant to
be a general-purpose graph layout algorithm.
"""
from collections import deque

BOX_WIDTH = 200
BOX_HEIGHT = 80
LAYER_GAP_X = 280
NODE_GAP_Y = 140
MARGIN_X = 60
MARGIN_Y = 60


def compute_layout(nodes, edges):
    node_ids = [n["id"] for n in nodes]
    incoming = {nid: set() for nid in node_ids}
    outgoing = {nid: set() for nid in node_ids}

    for e in edges:
        if e["from"] in outgoing and e["to"] in incoming:
            outgoing[e["from"]].add(e["to"])
            incoming[e["to"]].add(e["from"])

    roots = [nid for nid in node_ids if not incoming[nid]]
    if not roots:
        roots = [node_ids[0]]  # graph has a cycle or no clear root -- just start somewhere

    layer = {r: 0 for r in roots}
    visited = set(roots)
    queue = deque(roots)

    while queue:
        cur = queue.popleft()
        for nxt in outgoing[cur]:
            candidate_layer = layer[cur] + 1
            if nxt not in layer or candidate_layer > layer[nxt]:
                layer[nxt] = candidate_layer
            if nxt not in visited:
                visited.add(nxt)
                queue.append(nxt)

    for nid in node_ids:
        if nid not in layer:
            layer[nid] = 0  # disconnected node -- park it in the first column

    # group node ids by layer, preserving original relative order
    layers = {}
    for n in nodes:
        layers.setdefault(layer[n["id"]], []).append(n["id"])

    positions = {}
    for layer_index in sorted(layers.keys()):
        ids_in_layer = layers[layer_index]
        total_height = len(ids_in_layer) * BOX_HEIGHT + (len(ids_in_layer) - 1) * (NODE_GAP_Y - BOX_HEIGHT)
        start_y = MARGIN_Y
        x = MARGIN_X + layer_index * (BOX_WIDTH + LAYER_GAP_X)
        for i, nid in enumerate(ids_in_layer):
            y = start_y + i * NODE_GAP_Y
            positions[nid] = {"x": x, "y": y, "width": BOX_WIDTH, "height": BOX_HEIGHT}

    return positions
