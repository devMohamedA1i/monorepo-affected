from ops_monorepo_affected import affected, ci_matrix, package_for_file
from ops_monorepo_affected.cli import main

GRAPH = {
    "core": {"path": "packages/core", "deps": []},
    "ui": {"path": "packages/ui", "deps": ["core"]},
    "app": {"path": "apps/web", "deps": ["ui", "core"]},
    "docs": {"path": "apps/docs", "deps": []},
}


def test_longest_prefix():
    assert package_for_file(GRAPH, "apps/web/src/main.ts") == "app"
    assert package_for_file(GRAPH, "README.md") is None


def test_transitive_dependents():
    report = affected(GRAPH, ["packages/core/src/index.ts"])
    assert report["direct"] == ["core"]
    assert report["affected"] == ["app", "core", "ui"]
    assert report["dependents_only"] == ["app", "ui"]


def test_no_dependents_and_matrix():
    report = affected(GRAPH, ["packages/ui/button.tsx"], include_dependents=False)
    assert report["affected"] == ["ui"]
    matrix = ci_matrix(GRAPH, ["packages/core/a.py"])
    assert {row["package"] for row in matrix} == {"app", "core", "ui"}


def test_cli(tmp_path, capsys):
    import json

    graph = tmp_path / "graph.json"
    graph.write_text(json.dumps(GRAPH))
    assert main(["--graph", str(graph), "--changed", "packages/core/x.py", "--json"]) == 0
    assert '"ui"' in capsys.readouterr().out
