from src.pipeline_config import PipelineConfig


def test_pipeline_config_loads_from_json(tmp_path):
    path = tmp_path / "pipeline.json"
    path.write_text('{"max_revision_rounds": 1, "min_review_score": 9, "max_sources": 2, "max_chars_per_source": 500, "search_local_first": true}', encoding="utf-8")

    config = PipelineConfig.from_json(path)

    assert config.max_revision_rounds == 1
    assert config.min_review_score == 9
    assert config.max_sources == 2
