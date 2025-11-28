import os
from packages.parser.src.file_scanner import scan_sql_files

def test_scan_sql_files(tmp_path):
    # Create some sample files
    (tmp_path / "file1.sql").write_text("select 1;")
    (tmp_path / "file2.txt").write_text("not sql")
    (tmp_path / "nested").mkdir()
    (tmp_path / "nested" / "nested.sql").write_text("select 2;")

    result = scan_sql_files(str(tmp_path))

    # Only collect .sql files
    assert len(result) == 2
    assert any("file1.sql" in f for f in result)
    assert any("nested.sql" in f for f in result)
