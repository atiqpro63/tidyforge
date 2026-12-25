import json

from tidyforge.cli import main


def test_inspect_json(tmp_path, capsys):
    csv_file = tmp_path / "data.csv"
    csv_file.write_text("name,age\nAlice,30\nBob,\n", encoding="utf-8")
    assert main(["inspect", str(csv_file), "--json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["audit"]["rows"] == 2
    assert payload["audit"]["cols"] == 2
    assert payload["file"]
