"""FastAPI server for dependency visualization."""

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from mapper.parser import load_dependencies
from mapper.graph import (
    build_graph,
    export_graph_data,
    find_at_risk_dependencies,
    find_single_points_of_failure,
    find_critical_path,
    detect_circular_dependencies,
    get_team_metrics,
)

app = FastAPI(title="Cross-Team Dependency Mapper")

CONFIG_PATH = "data/dependencies.yaml"


@app.get("/api/graph")
def get_graph():
    config = load_dependencies(CONFIG_PATH)
    G = build_graph(config)
    return export_graph_data(G)


@app.get("/api/analysis")
def get_analysis():
    config = load_dependencies(CONFIG_PATH)
    G = build_graph(config)
    return {
        "program": config["program"],
        "quarter": config.get("quarter", ""),
        "metrics": get_team_metrics(G),
        "at_risk": find_at_risk_dependencies(G),
        "spofs": find_single_points_of_failure(G),
        "critical_paths": find_critical_path(G)[:3],
        "cycles": detect_circular_dependencies(G),
    }


@app.get("/", response_class=HTMLResponse)
def index():
    return """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Cross-Team Dependency Mapper</title>
    <script src="https://unpkg.com/vis-network/standalone/umd/vis-network.min.js"></script>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; background: #f5f5f5; }
        .header { background: #0f3460; color: white; padding: 1rem 2rem; display: flex; justify-content: space-between; align-items: center; }
        .header h1 { font-size: 1.3rem; }
        .main { display: grid; grid-template-columns: 1fr 350px; height: calc(100vh - 56px); }
        #graph { background: white; border-right: 1px solid #ddd; }
        .sidebar { overflow-y: auto; padding: 1rem; background: #fafafa; }
        .sidebar h2 { font-size: 1rem; color: #0f3460; margin: 1rem 0 0.5rem; text-transform: uppercase; letter-spacing: 1px; }
        .sidebar h2:first-child { margin-top: 0; }
        .risk-item { background: white; border-radius: 6px; padding: 0.75rem; margin-bottom: 0.5rem; border-left: 4px solid #c62828; box-shadow: 0 1px 2px rgba(0,0,0,0.05); }
        .risk-item.high { border-left-color: #e65100; }
        .risk-item .risk-label { font-size: 0.7rem; font-weight: 700; text-transform: uppercase; letter-spacing: 0.5px; }
        .risk-item .risk-label.critical { color: #c62828; }
        .risk-item .risk-label.high { color: #e65100; }
        .risk-item .deliverable { font-weight: 500; margin: 0.25rem 0; font-size: 0.85rem; }
        .risk-item .teams { font-size: 0.8rem; color: #666; }
        .metric-row { display: flex; justify-content: space-between; padding: 0.4rem 0; border-bottom: 1px solid #eee; font-size: 0.85rem; }
        .metric-row:last-child { border-bottom: none; }
        .spof { background: #fff3e0; border-radius: 6px; padding: 0.75rem; margin-bottom: 0.5rem; font-size: 0.85rem; }
        .path { background: #e3f2fd; border-radius: 6px; padding: 0.75rem; margin-bottom: 0.5rem; font-size: 0.85rem; }
        .legend { display: flex; gap: 1rem; flex-wrap: wrap; padding: 0.75rem; background: white; border-radius: 6px; margin-bottom: 1rem; }
        .legend-item { display: flex; align-items: center; gap: 0.3rem; font-size: 0.8rem; }
        .legend-dot { width: 12px; height: 12px; border-radius: 50%; }
    </style>
</head>
<body>
    <div class="header">
        <h1>Cross-Team Dependency Mapper</h1>
        <span id="program-name"></span>
    </div>
    <div class="main">
        <div id="graph"></div>
        <div class="sidebar">
            <div class="legend">
                <div class="legend-item"><div class="legend-dot" style="background:#c62828"></div> Critical</div>
                <div class="legend-item"><div class="legend-dot" style="background:#e65100"></div> High</div>
                <div class="legend-item"><div class="legend-dot" style="background:#f57f17"></div> Medium</div>
                <div class="legend-item"><div class="legend-dot" style="background:#2e7d32"></div> Low</div>
                <div class="legend-item"><span style="border-bottom:2px dashed #999;width:20px;display:inline-block"></span> Consumes</div>
                <div class="legend-item"><span style="border-bottom:2px solid #999;width:20px;display:inline-block"></span> Blocks</div>
            </div>
            <h2>At-Risk Dependencies</h2>
            <div id="risks"></div>
            <h2>Single Points of Failure</h2>
            <div id="spofs"></div>
            <h2>Critical Paths</h2>
            <div id="paths"></div>
            <h2>Team Metrics</h2>
            <div id="metrics"></div>
        </div>
    </div>

    <script>
        async function init() {
            const [graphRes, analysisRes] = await Promise.all([
                fetch('/api/graph').then(r => r.json()),
                fetch('/api/analysis').then(r => r.json())
            ]);

            document.getElementById('program-name').textContent = analysisRes.program + ' — ' + analysisRes.quarter;

            // Render graph
            const nodes = new vis.DataSet(graphRes.nodes.map(n => ({
                id: n.id, label: n.label + '\\n(' + n.members + ')',
                size: n.size, font: { size: 14, face: 'system-ui' },
                color: { background: '#e3f2fd', border: '#0f3460', highlight: { background: '#bbdefb', border: '#0f3460' } },
                borderWidth: 2, shape: 'box', margin: 10
            })));

            const edges = new vis.DataSet(graphRes.edges.map((e, i) => ({
                id: i, from: e.from, to: e.to, label: '',
                color: { color: e.color, highlight: e.color },
                dashes: e.dashes, width: e.risk === 'critical' ? 3 : e.risk === 'high' ? 2.5 : 1.5,
                arrows: 'to', title: e.label + ' [' + e.risk + ']',
                smooth: { type: 'curvedCW', roundness: 0.2 }
            })));

            new vis.Network(document.getElementById('graph'), { nodes, edges }, {
                physics: { solver: 'forceAtlas2Based', forceAtlas2Based: { gravitationalConstant: -80, springLength: 200 } },
                interaction: { hover: true, tooltipDelay: 100 }
            });

            // Render risks
            const risksHtml = analysisRes.at_risk.map(r =>
                '<div class="risk-item ' + r.risk + '">' +
                '<div class="risk-label ' + r.risk + '">' + r.risk + '</div>' +
                '<div class="deliverable">' + r.deliverable + '</div>' +
                '<div class="teams">' + r.from + ' → ' + r.to + ' | Due: ' + r.due_date + '</div></div>'
            ).join('');
            document.getElementById('risks').innerHTML = risksHtml || '<p style="font-size:0.85rem;color:#666">No at-risk dependencies</p>';

            // Render SPOFs
            const spofsHtml = analysisRes.spofs.map(s => {
                if (s.blocks_count) return '<div class="spof"><strong>' + s.team + '</strong> blocks ' + s.blocks_count + ' teams: ' + s.blocks.join(', ') + '</div>';
                return '<div class="spof"><strong>' + s.team + '</strong> depends on ' + s.blocked_by_count + ' blockers: ' + s.blockers.join(', ') + '</div>';
            }).join('');
            document.getElementById('spofs').innerHTML = spofsHtml || '<p style="font-size:0.85rem;color:#666">No single points of failure</p>';

            // Render critical paths
            const pathsHtml = analysisRes.critical_paths.map(p =>
                '<div class="path">' + p.join(' → ') + ' (length: ' + p.length + ')</div>'
            ).join('');
            document.getElementById('paths').innerHTML = pathsHtml || '<p style="font-size:0.85rem;color:#666">No critical paths found</p>';

            // Render metrics
            const metricsHtml = analysisRes.metrics.map(m =>
                '<div class="metric-row"><span><strong>' + m.team + '</strong></span>' +
                '<span>In:' + m.depends_on + ' Out:' + m.depended_by + ' Risk:' + m.at_risk_deps + '</span></div>'
            ).join('');
            document.getElementById('metrics').innerHTML = metricsHtml;
        }
        init();
    </script>
</body>
</html>"""


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
