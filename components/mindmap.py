import json
import networkx as nx
from pyvis.network import Network
import streamlit.components.v1 as components
import tempfile
import os

BRANCH_COLORS = {
    "Definition":     "#7C3AED",
    "Advantages":     "#059669",
    "Disadvantages":  "#DC2626",
    "Importance":     "#D97706",
    "Examples":       "#2563EB",
    "Applications":   "#0891B2",
    "Future Scope":   "#7C3AED",
    "Detailed Notes": "#9333EA",
    "Related":        "#BE185D",
}

NODE_ICONS = {
    "Definition":     "📖",
    "Advantages":     "✅",
    "Disadvantages":  "⚠️",
    "Importance":     "⭐",
    "Examples":       "💡",
    "Applications":   "🚀",
    "Future Scope":   "🔮",
    "Detailed Notes": "📝",
    "Related":        "🔗",
}


def _truncate(text: str, n: int = 40) -> str:
    return text if len(text) <= n else text[:n] + "…"


def build_mind_map_html(topic: str, content: dict) -> str:
    net = Network(
        height="620px",
        width="100%",
        bgcolor="#0f0f1a",
        font_color="#ffffff",
        directed=False,
    )
    net.set_options("""
    {
      "physics": {
        "enabled": true,
        "barnesHut": {
          "gravitationalConstant": -8000,
          "centralGravity": 0.3,
          "springLength": 180,
          "springConstant": 0.04,
          "damping": 0.09
        }
      },
      "interaction": {
        "hover": true,
        "zoomView": true,
        "dragNodes": true,
        "tooltipDelay": 200
      },
      "edges": {
        "smooth": {"type": "dynamic"},
        "width": 2,
        "color": {"inherit": "from"},
        "arrows": {"to": {"enabled": false}}
      },
      "nodes": {
        "borderWidth": 2,
        "shadow": true,
        "font": {"size": 14, "face": "Inter, sans-serif"}
      }
    }
    """)

    # Center node
    net.add_node(
        topic,
        label=topic,
        size=45,
        color={"background": "#6D28D9", "border": "#A78BFA", "highlight": {"background": "#7C3AED", "border": "#C4B5FD"}},
        font={"size": 18, "bold": True, "color": "#FFFFFF"},
        shape="ellipse",
        title=f"<b style='color:#A78BFA'>🧠 {topic}</b>",
    )

    branches = _extract_branches(content)

    for branch_name, sub_items in branches.items():
        color = BRANCH_COLORS.get(branch_name, "#6366F1")
        icon = NODE_ICONS.get(branch_name, "•")
        branch_id = f"branch_{branch_name}"

        net.add_node(
            branch_id,
            label=f"{icon} {branch_name}",
            size=28,
            color={"background": color, "border": "#FFFFFF30", "highlight": {"background": color, "border": "#FFFFFF"}},
            font={"size": 13, "bold": True, "color": "#FFFFFF"},
            shape="box",
            title=f"<b style='color:{color}'>{icon} {branch_name}</b>",
        )
        net.add_edge(topic, branch_id, width=3, color=color + "99")

        for i, item in enumerate(sub_items[:5]):
            child_id = f"{branch_id}_child_{i}"
            label = _truncate(item, 35)
            net.add_node(
                child_id,
                label=label,
                size=16,
                color={"background": color + "55", "border": color, "highlight": {"background": color + "88", "border": color}},
                font={"size": 11, "color": "#E2E8F0"},
                shape="dot",
                title=f"<div style='max-width:220px;padding:6px;color:#fff;background:#1e1e2e;border-radius:6px;font-size:12px'>{item}</div>",
            )
            net.add_edge(branch_id, child_id, width=1.5, color=color + "66")

    with tempfile.NamedTemporaryFile(suffix=".html", delete=False, mode="w", encoding="utf-8") as f:
        tmp_path = f.name

    net.save_graph(tmp_path)

    with open(tmp_path, "r", encoding="utf-8") as f:
        html = f.read()

    os.unlink(tmp_path)
    return html


def _extract_branches(content: dict) -> dict:
    branches = {}

    if "definition" in content:
        d = content["definition"]
        sentences = [s.strip() for s in d.split(".") if s.strip()]
        branches["Definition"] = sentences[:3] if sentences else [d[:80]]

    if "advantages" in content:
        adv = content["advantages"]
        if isinstance(adv, list):
            branches["Advantages"] = [str(a).lstrip("•-* ") for a in adv[:6]]

    if "disadvantages" in content:
        dis = content["disadvantages"]
        if isinstance(dis, list):
            branches["Disadvantages"] = [str(d).lstrip("•-* ") for d in dis[:6]]

    if "importance" in content:
        imp = content["importance"]
        sentences = [s.strip() for s in imp.split(".") if len(s.strip()) > 20]
        branches["Importance"] = sentences[:4]

    if "examples" in content:
        exs = content["examples"]
        if isinstance(exs, list):
            branches["Examples"] = [
                e.get("title", str(e)) if isinstance(e, dict) else str(e)
                for e in exs[:5]
            ]

    if "applications" in content:
        apps = content["applications"]
        if isinstance(apps, list):
            branches["Applications"] = [
                a.get("field", str(a)) if isinstance(a, dict) else str(a)
                for a in apps[:5]
            ]

    if "future_scope" in content:
        fs = content["future_scope"]
        sentences = [s.strip() for s in fs.split(".") if len(s.strip()) > 20]
        branches["Future Scope"] = sentences[:4]

    if "explanation" in content:
        exp = content["explanation"]
        sentences = [s.strip() for s in exp.split(".") if len(s.strip()) > 20]
        branches["Detailed Notes"] = sentences[:5]

    if "related" in content:
        rel = content["related"]
        if isinstance(rel, list):
            branches["Related"] = [
                r.get("concept", str(r)) if isinstance(r, dict) else str(r)
                for r in rel[:8]
            ]

    return branches


def render_mind_map(topic: str, content: dict, height: int = 640):
    html = build_mind_map_html(topic, content)
    components.html(html, height=height, scrolling=False)
