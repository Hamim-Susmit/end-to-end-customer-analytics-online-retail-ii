from scripts.run_sql_folder import load_sql_files, split_statements


def test_order(tmp_path):
    (tmp_path / '02.sql').write_text('SELECT 2;')
    (tmp_path / '01.sql').write_text('SELECT 1;')
    assert [p.name for p in load_sql_files(tmp_path)] == ['01.sql', '02.sql']


def test_split():
    assert len(split_statements("SELECT ';'; SELECT 2;")) == 2
