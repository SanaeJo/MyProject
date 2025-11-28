import yaml
from packages.parser.src.yaml_generator import generate_manifests
import os

def test_yaml_output_format(tmp_path):
    # Prepare fake objects in the internal format
    objects = [
        {
            "file": "tables/orders.sql",
            "type": "table",
            "database": "analytics",
            "schema": "sales",
            "depends_on": [
                {
                    "database": "analytics",
                    "schema": "sales",
                    "files": ["tables/customers.sql"]
                }
            ]
        }
    ]

    output_dir = tmp_path / ".output_test"
    generate_manifests(objects, str(output_dir))

    tables_yaml_path = output_dir / "tables.yml"

    assert tables_yaml_path.exists()

    content = yaml.safe_load(tables_yaml_path.read_text())

    assert isinstance(content, list)
    assert len(content) == 1

    entry = content[0]
    assert entry["file"] == "tables/orders.sql"
    assert entry["schema"] == "sales"
    assert entry["database"] == "analytics"

    dep = entry["depends_on"][0]
    assert dep["files"] == ["tables/customers.sql"]
