from packages.parser.src.sql_parser import parse_sql_file

def test_parse_sql_file_basic(tmp_path):
    sql = """
    create table sales.orders as
    select * from sales.customers;
    """

    file = tmp_path / "orders.sql"
    file.write_text(sql)

    result = parse_sql_file(str(file))

    assert len(result) == 1
    obj = result[0]

    assert obj["type"] == "table"
    assert obj["schema"] == "sales"
    assert obj["file"].endswith("tables/orders.sql")

    # Dependency extracted
    deps = obj["depends_on"]
    assert len(deps) == 1
    assert deps[0]["schema"] == "sales"
    assert deps[0]["database"] is None
    assert deps[0]["files"] == ["tables/customers.sql"]
