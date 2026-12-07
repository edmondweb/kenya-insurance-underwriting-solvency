from src.inventory_tables import topics, inspect_csv


def test_topic_tags():
    result = topics("Motor Private: combined ratio and net claims incurred")
    assert {"class", "underwriting", "claims"}.issubset(result)
    assert "capital" not in result
    assert "capital" in topics("Capital adequacy ratio")


def test_inspect_csv_preserves_shape(tmp_path):
    path = tmp_path / "table.csv"
    path.write_text('Class,Premium,Claims\nMedical,100,80\n', encoding="utf-8")
    rows, columns, preview, content = inspect_csv(path)
    assert (rows, columns) == (2, 3)
    assert "Medical" in preview
    assert "premium" in topics(content)
