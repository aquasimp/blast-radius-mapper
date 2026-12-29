from pathlib import Path
from unittest.mock import patch

from blast_radius_mapper.cli import main
from blast_radius_mapper.models import AnalysisConfig
from blast_radius_mapper.pipeline import analyze_project

FIXTURE = Path(__file__).parent / "fixtures" / "simple_project"


def test_graph_command_honors_max_nodes():
    with patch("blast_radius_mapper.pipeline.render_full_graph") as render:
        assert main(["graph", str(FIXTURE), "--max-nodes", "3"]) == 0
        assert render.call_args.kwargs["max_nodes"] == 3
        assert main(["graph", str(FIXTURE), "--max-nodes", "0"]) == 1
        render.assert_called_once()


def test_unresolved_calls_belong_to_their_caller(tmp_path):
    (tmp_path / "demo.py").write_text(
        "def caller(): missing_hook()\ndef other(): another_hook()\n", encoding="utf-8"
    )
    config = AnalysisConfig(
        project_root=tmp_path, target_function="demo.caller", output_path=tmp_path / "report.html"
    )
    result = analyze_project(config)
    assert result.unresolved_calls == ["missing_hook"]
    assert not result.direct_callers
