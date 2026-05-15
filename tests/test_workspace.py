from src.workspace import ArtifactWorkspace


def test_artifact_workspace_writes_artifacts_and_state(tmp_path):
    workspace = ArtifactWorkspace.create("写一份 LLM Agent 报告", base_dir=tmp_path)

    workspace.write_text("draft.md", "hello")
    workspace.write_json("plan.json", {"steps": ["a"]})
    workspace.set_state("PLANNED")

    assert workspace.path("draft.md").read_text(encoding="utf-8") == "hello"
    assert workspace.read_json("plan.json")["steps"] == ["a"]
    state = workspace.read_json("state.json")
    assert state["state"] == "PLANNED"
    assert "STARTED" in state["history"]
