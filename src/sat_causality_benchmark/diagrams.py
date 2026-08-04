"""Generate causal graph comparison diagrams for the synthetic school example."""

from __future__ import annotations

from dataclasses import dataclass
from html import escape
from pathlib import Path


OUTPUT_DIR = Path("data/outputs/diagrams")


@dataclass(frozen=True)
class GraphSpec:
    slug: str
    title: str
    description: str
    edges: tuple[tuple[str, str], ...]
    treatment: str | None = None
    outcome: str | None = None


GRAPHS: tuple[GraphSpec, ...] = (
    GraphSpec(
        slug="hidden-true-process-individual",
        title="Hidden True Process: Individual",
        description=(
            "Individual SAT framing. Student SES is individual; school environment SES "
            "shapes school factors and school choice."
        ),
        edges=(
            ("school_environment_ses", "school_choice"),
            ("school_environment_ses", "school_factors"),
            ("student_ses", "prior_ability"),
            ("student_ses", "tutoring"),
            ("student_ses", "school_choice"),
            ("prior_ability", "school_choice"),
            ("prior_ability", "sat_score"),
            ("motivation", "tutoring"),
            ("motivation", "sat_score"),
            ("tutoring", "sat_score"),
            ("school_choice", "school"),
            ("school", "school_factors"),
            ("school_factors", "sat_score"),
        ),
        treatment="school",
        outcome="sat_score",
    ),
    GraphSpec(
        slug="hidden-true-process-aggregate",
        title="Hidden True Process: Aggregate",
        description=(
            "School-average SAT framing. Average student SES is composition; school "
            "environment SES shapes composition and school factors."
        ),
        edges=(
            ("school_environment_ses", "avg_student_ses"),
            ("school_environment_ses", "school_factors"),
            ("avg_student_ses", "avg_prior_ability"),
            ("avg_student_ses", "avg_tutoring"),
            ("avg_student_ses", "sat_participation_rate"),
            ("school", "school_factors"),
            ("avg_prior_ability", "avg_sat"),
            ("avg_tutoring", "avg_sat"),
            ("sat_participation_rate", "avg_sat"),
            ("school_factors", "avg_sat"),
        ),
        treatment="school",
        outcome="avg_sat",
    ),
    GraphSpec(
        slug="observed-aggregate-baseline",
        title="Observed Aggregate Baseline",
        description=(
            "The meetup-style aggregate model. It is easy to estimate, but it omits "
            "student selection, prior ability, school-origin mechanisms, and SAT participation."
        ),
        edges=(
            ("pct_frpm", "charter"),
            ("pct_frpm", "math_sat"),
            ("k12_enrollment", "charter"),
            ("k12_enrollment", "math_sat"),
            ("charter", "math_sat"),
        ),
        treatment="charter",
        outcome="math_sat",
    ),
    GraphSpec(
        slug="aggregate-with-participation",
        title="Aggregate With SAT Participation",
        description=(
            "Adds SAT participation as a visible aggregate mechanism so the score is not "
            "treated as if every school has the same tested population."
        ),
        edges=(
            ("frpm_proxy", "charter"),
            ("frpm_proxy", "sat_participation_rate"),
            ("frpm_proxy", "avg_sat"),
            ("enrollment", "sat_participation_rate"),
            ("enrollment", "avg_sat"),
            ("charter", "sat_participation_rate"),
            ("charter", "avg_sat"),
            ("sat_participation_rate", "avg_sat"),
        ),
        treatment="charter",
        outcome="avg_sat",
    ),
    GraphSpec(
        slug="aggregate-with-background-proxies",
        title="Aggregate With Background Proxies",
        description=(
            "The strongest synthetic aggregate version. It allows school-level averages "
            "of normally hidden student background variables into the model."
        ),
        edges=(
            ("school_environment_ses", "avg_student_ses"),
            ("school_environment_ses", "charter"),
            ("school_environment_ses", "school_factors_proxy"),
            ("avg_student_ses", "avg_prior_ability"),
            ("avg_student_ses", "charter"),
            ("avg_student_ses", "avg_sat"),
            ("avg_student_ses", "school_factors_proxy"),
            ("avg_prior_ability", "avg_sat"),
            ("charter", "school_factors_proxy"),
            ("school_factors_proxy", "avg_sat"),
            ("charter", "avg_sat"),
        ),
        treatment="charter",
        outcome="avg_sat",
    ),
    GraphSpec(
        slug="student-level-model",
        title="Student-Level Model",
        description=(
            "A better causal question because individual background, tutoring, motivation, "
            "and school exposure are represented separately."
        ),
        edges=(
            ("student_ses", "prior_ability"),
            ("student_ses", "tutoring"),
            ("student_ses", "school_choice"),
            ("prior_ability", "school_choice"),
            ("prior_ability", "sat_score"),
            ("motivation", "tutoring"),
            ("motivation", "sat_score"),
            ("tutoring", "sat_score"),
            ("school_choice", "school"),
            ("school", "school_factors"),
            ("school_factors", "sat_score"),
        ),
        treatment="school_factors",
        outcome="sat_score",
    ),
)


def _nodes(edges: tuple[tuple[str, str], ...]) -> list[str]:
    return sorted({node for edge in edges for node in edge})


def _layers(spec: GraphSpec) -> list[list[str]]:
    nodes = _nodes(spec.edges)
    incoming = {node: set[str]() for node in nodes}
    outgoing = {node: set[str]() for node in nodes}

    for source, target in spec.edges:
        incoming[target].add(source)
        outgoing[source].add(target)

    level: dict[str, int] = {}
    remaining = set(nodes)

    while remaining:
        ready = sorted(node for node in remaining if incoming[node].issubset(level))
        if not ready:
            raise ValueError(f"Graph contains a cycle or unresolved dependency: {spec.slug}")
        for node in ready:
            level[node] = 0 if not incoming[node] else 1 + max(level[parent] for parent in incoming[node])
            remaining.remove(node)

    grouped: list[list[str]] = []
    for layer_number in range(max(level.values()) + 1):
        layer_nodes = [node for node in nodes if level[node] == layer_number]
        layer_nodes.sort(key=lambda node: (-len(outgoing[node]), node))
        grouped.append(layer_nodes)
    return grouped


def _node_label(node: str) -> str:
    return node.replace("_", " ")


def _wrap_label(label: str, max_chars: int = 18) -> list[str]:
    words = label.split()
    lines: list[str] = []
    current = ""
    for word in words:
        candidate = word if not current else f"{current} {word}"
        if len(candidate) <= max_chars:
            current = candidate
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines or [label]


def render_svg(spec: GraphSpec) -> str:
    layers = _layers(spec)
    node_width = 168
    node_height = 54
    x_gap = 120
    y_gap = 42
    margin_x = 48
    margin_y = 54
    title_height = 64

    width = margin_x * 2 + len(layers) * node_width + max(0, len(layers) - 1) * x_gap
    max_layer_size = max(len(layer) for layer in layers)
    graph_height = max_layer_size * node_height + max(0, max_layer_size - 1) * y_gap
    height = title_height + margin_y * 2 + graph_height

    positions: dict[str, tuple[float, float]] = {}
    for layer_index, layer in enumerate(layers):
        layer_height = len(layer) * node_height + max(0, len(layer) - 1) * y_gap
        start_y = title_height + margin_y + (graph_height - layer_height) / 2
        x = margin_x + layer_index * (node_width + x_gap)
        for row_index, node in enumerate(layer):
            y = start_y + row_index * (node_height + y_gap)
            positions[node] = (x, y)

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc">',
        f"<title>{escape(spec.title)}</title>",
        f"<desc>{escape(spec.description)}</desc>",
        "<defs>",
        '<marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" '
        'markerWidth="8" markerHeight="8" orient="auto-start-reverse">',
        '<path d="M 0 0 L 10 5 L 0 10 z" fill="#384252" />',
        "</marker>",
        "</defs>",
        '<rect width="100%" height="100%" fill="#f8fafc" />',
        f'<text x="{margin_x}" y="34" font-family="Inter, Arial, sans-serif" '
        f'font-size="22" font-weight="700" fill="#111827">{escape(spec.title)}</text>',
        f'<text x="{margin_x}" y="58" font-family="Inter, Arial, sans-serif" '
        f'font-size="13" fill="#536171">{escape(spec.description)}</text>',
    ]

    for source, target in spec.edges:
        source_x, source_y = positions[source]
        target_x, target_y = positions[target]
        x1 = source_x + node_width
        y1 = source_y + node_height / 2
        x2 = target_x
        y2 = target_y + node_height / 2
        mid_x = (x1 + x2) / 2
        parts.append(
            f'<path d="M {x1:.1f} {y1:.1f} C {mid_x:.1f} {y1:.1f}, '
            f'{mid_x:.1f} {y2:.1f}, {x2 - 8:.1f} {y2:.1f}" '
            'fill="none" stroke="#384252" stroke-width="1.6" marker-end="url(#arrow)" />'
        )

    for node, (x, y) in positions.items():
        if node == spec.treatment:
            fill = "#fff7ed"
            stroke = "#f97316"
        elif node == spec.outcome:
            fill = "#ecfdf5"
            stroke = "#10b981"
        else:
            fill = "#ffffff"
            stroke = "#cbd5e1"

        parts.append(
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{node_width}" height="{node_height}" '
            f'rx="8" fill="{fill}" stroke="{stroke}" stroke-width="1.5" />'
        )

        lines = _wrap_label(_node_label(node))
        line_height = 15
        text_y = y + node_height / 2 - ((len(lines) - 1) * line_height / 2) + 5
        for line_index, line in enumerate(lines):
            parts.append(
                f'<text x="{x + node_width / 2:.1f}" y="{text_y + line_index * line_height:.1f}" '
                'text-anchor="middle" font-family="Inter, Arial, sans-serif" '
                f'font-size="13" font-weight="600" fill="#111827">{escape(line)}</text>'
            )

    parts.append("</svg>")
    return "\n".join(parts)


def _write_html(output_dir: Path) -> None:
    cards = []
    for spec in GRAPHS:
        cards.append(
            f"""
            <article class="card">
              <h2>{escape(spec.title)}</h2>
              <p>{escape(spec.description)}</p>
              <a href="{spec.slug}.svg">
                <img src="{spec.slug}.svg" alt="{escape(spec.title)} diagram">
              </a>
            </article>
            """
        )

    html = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Synthetic School Causal Graphs</title>
  <style>
    :root {{
      color-scheme: light;
      font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
      background: #eef2f7;
      color: #111827;
    }}
    body {{
      margin: 0;
      padding: 32px;
    }}
    main {{
      max-width: 1440px;
      margin: 0 auto;
    }}
    header {{
      margin-bottom: 24px;
    }}
    h1 {{
      margin: 0 0 8px;
      font-size: clamp(28px, 4vw, 44px);
      line-height: 1.05;
    }}
    .intro {{
      max-width: 900px;
      margin: 0;
      color: #475569;
      font-size: 16px;
      line-height: 1.55;
    }}
    .legend {{
      display: flex;
      flex-wrap: wrap;
      gap: 12px;
      margin: 18px 0 0;
      color: #334155;
      font-size: 14px;
    }}
    .legend span {{
      display: inline-flex;
      align-items: center;
      gap: 8px;
    }}
    .swatch {{
      width: 18px;
      height: 12px;
      border-radius: 3px;
      border: 1px solid #cbd5e1;
      background: #fff;
    }}
    .swatch.treatment {{
      background: #fff7ed;
      border-color: #f97316;
    }}
    .swatch.outcome {{
      background: #ecfdf5;
      border-color: #10b981;
    }}
    .grid {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(min(100%, 520px), 1fr));
      gap: 18px;
    }}
    .card {{
      background: #ffffff;
      border: 1px solid #d8e0ea;
      border-radius: 8px;
      padding: 16px;
      min-width: 0;
    }}
    .card h2 {{
      margin: 0 0 6px;
      font-size: 18px;
    }}
    .card p {{
      margin: 0 0 14px;
      color: #536171;
      line-height: 1.45;
    }}
    .card a {{
      display: block;
    }}
    img {{
      width: 100%;
      height: auto;
      border: 1px solid #e2e8f0;
      border-radius: 6px;
      background: #f8fafc;
    }}
  </style>
</head>
<body>
  <main>
    <header>
      <h1>Synthetic School Causal Graphs</h1>
      <p class="intro">
        Compare the hidden true data-generating process with aggregate and student-level models.
        The goal is to see exactly which assumptions each diagram makes visible or hides.
      </p>
      <div class="legend" aria-label="Diagram legend">
        <span><i class="swatch treatment"></i> treatment</span>
        <span><i class="swatch outcome"></i> outcome</span>
        <span><i class="swatch"></i> other variable</span>
      </div>
    </header>
    <section class="grid">
      {"".join(cards)}
    </section>
  </main>
</body>
</html>
"""
    (output_dir / "index.html").write_text(html, encoding="utf-8")


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    expected_svg_paths = {OUTPUT_DIR / f"{spec.slug}.svg" for spec in GRAPHS}
    for stale_path in OUTPUT_DIR.glob("*.svg"):
        if stale_path not in expected_svg_paths:
            stale_path.unlink()
    for spec in GRAPHS:
        (OUTPUT_DIR / f"{spec.slug}.svg").write_text(render_svg(spec), encoding="utf-8")
    _write_html(OUTPUT_DIR)
    print(f"Wrote {len(GRAPHS)} SVG diagrams and index.html to {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
