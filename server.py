"""
MCP server that turns a described system (nodes + connections) into a real,
editable .excalidraw diagram file.

Run: python3 server.py
Then point Claude Desktop's config at this file (see README.md).
"""
from pathlib import Path
import json
import re
from mcp.server.fastmcp import FastMCP
from excalidraw_gen import build_excalidraw_file

OUTPUT_DIR = Path(__file__).parent / "outputs"
OUTPUT_DIR.mkdir(exist_ok=True)

mcp = FastMCP("diagram-agent")


def _safe_filename(title: str) -> str:
    slug = re.sub(r"[^a-zA-Z0-9]+", "_", title.strip().lower()).strip("_")
    return f"{slug or 'diagram'}.excalidraw"


@mcp.tool()
def generate_diagram(title: str, nodes: list[dict], edges: list[dict]) -> str:
    """Generate an editable Excalidraw diagram (.excalidraw file) from a
    system description.

    Args:
        title: Short name for the diagram, used as the output filename.
        nodes: List of components, each {"id": "short_id", "label": "Display Name"}.
            id should be a short lowercase slug (e.g. "gateway"), label is
            what's shown in the box (e.g. "API Gateway").
        edges: List of connections, each {"from": "id", "to": "id"}. Both
            ids must match a node's id. Represents data/control flow
            direction, drawn as an arrow from -> to.

    Returns:
        The absolute file path of the generated .excalidraw file, and a
        summary of what was drawn. Open the file at excalidraw.com (File >
        Open) or in the Excalidraw desktop app to view and edit it.
    """
    if not nodes:
        return "Error: at least one node is required."

    node_ids = {n["id"] for n in nodes}
    invalid_edges = [e for e in edges if e["from"] not in node_ids or e["to"] not in node_ids]
    if invalid_edges:
        return (f"Error: {len(invalid_edges)} edge(s) reference a node id not in "
                f"the nodes list: {invalid_edges}")

    doc = build_excalidraw_file(title, nodes, edges)
    filename = _safe_filename(title)
    output_path = OUTPUT_DIR / filename

    with open(output_path, "w") as f:
        json.dump(doc, f, indent=2)

    return (f"Diagram generated: {output_path}\n"
            f"{len(nodes)} components, {len(edges)} connections.\n"
            f"Open it at https://excalidraw.com (File > Open) or in the Excalidraw "
            f"desktop app to view and edit.")


if __name__ == "__main__":
    mcp.run(transport="stdio")
