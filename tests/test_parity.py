from olist import parity, sql


def test_sql_and_pandas_agree(frames, tmp_path):
    db_path = sql.build(frames, tmp_path / "olist-test.sqlite")
    mismatches = parity.compare(frames, db_path)
    assert mismatches == [], "\n".join(mismatches)
