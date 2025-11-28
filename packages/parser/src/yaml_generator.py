"""
YAML generator: writes one YAML file per object type following the project format.

- One YAML file per object type (tables, views, procedures, tasks, pipes, stages, file_formats)
- Entries sorted alphabetically by "file"
- YAML structure for each entry:

  - file: tables/myfile.sql
    database: dba
    schema: schema_a
    depends_on:
      - database: db1
        schema: schema1
        files: [tables/filea.sql, pipes/fileb.sql]
      - database: db2
        schema: schema2
        files: [tables/filec.sql]

Every run overwrites the content of .output_parser.
"""

import os
import yaml

from .utils import ensure_clean_directory, logger


# -------------------------------------------------
# Custom type for inline lists (only for "files")
# -------------------------------------------------

class InlineList(list):
    """Just a marker class to force inline YAML style for 'files' lists."""
    pass


class InlineListDumper(yaml.SafeDumper):
    """Custom dumper that renders InlineList in flow style ( [a, b] )."""
    pass


def represent_inline_list(dumper, data):
    return dumper.represent_sequence(
        'tag:yaml.org,2002:seq',
        data,
        flow_style=True,   # <-- inline [a, b, c]
    )


# Register the representer only for InlineList (not for all lists!)
InlineListDumper.add_representer(InlineList, represent_inline_list)


# -------------------------------------------------
# Classification helpers
# -------------------------------------------------

def classify_objects(objects: list):
    """
    Group parsed objects by type.

    Input objects come from sql_parser.parse_sql_file and look like:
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
            },
            ...
        ]
    }
    """
    mapping = {
        "table": [],
        "view": [],
        "materialized_view": [],
        "procedure": [],
        "task": [],
        "pipe": [],
        "stage": [],
        "file_format": [],
    }

    for obj in objects:
        obj_type = obj.get("type")
        if obj_type in mapping:
            mapping[obj_type].append(obj)
        else:
            logger.warning(f"Unknown object type encountered: {obj_type}")

    return mapping


def build_yaml_entries(objects: list):
    """
    Convert internal objects to the exact YAML structure required by the spec.

    We REMOVE the "type" field and keep only:
    - file
    - database
    - schema
    - depends_on (list)
        - database
        - schema
        - files (InlineList -> inline [a, b, c])
    """
    entries = []

    for obj in objects:
        deps_yaml = []
        for dep in obj.get("depends_on", []):
            files = dep.get("files") or []
            deps_yaml.append({
                "database": dep.get("database"),
                "schema": dep.get("schema"),
                "files": InlineList(files),
            })

        entry = {
            "file": obj.get("file"),
            "database": obj.get("database"),
            "schema": obj.get("schema"),
            "depends_on": deps_yaml,
        }
        entries.append(entry)

    # sort alphabetically by file path
    entries.sort(key=lambda x: x.get("file") or "")
    return entries


def write_yaml_file(items: list, output_path: str):
    """
    Write a list of entries to a YAML file using the InlineListDumper
    so that 'files' appear as [a.sql, b.sql] but the top-level list
    and 'depends_on' list stay in normal block style.
    """
    with open(output_path, "w") as f:
        yaml.dump(
            items,
            f,
            sort_keys=False,
            Dumper=InlineListDumper,
        )
    logger.info(f"Wrote YAML file: {output_path}")


# -------------------------------------------------
# Main manifest generation function
# -------------------------------------------------

def generate_manifests(objects: list, output_dir: str):
    """
    Clean the output directory and generate YAML manifests for all object types.
    Also writes a global all_objects.yml containing all entries.
    """
    logger.info(f"Generating manifests in: {output_dir}")
    ensure_clean_directory(output_dir)  # <-- overwrite .output_parser at every run

    classified = classify_objects(objects)

    # Build YAML entries per type (tables + views + ...)
    tables_entries = build_yaml_entries(classified["table"])
    views_entries = build_yaml_entries(classified["view"] + classified["materialized_view"])
    procedures_entries = build_yaml_entries(classified["procedure"])
    tasks_entries = build_yaml_entries(classified["task"])
    pipes_entries = build_yaml_entries(classified["pipe"])
    stages_entries = build_yaml_entries(classified["stage"])
    file_formats_entries = build_yaml_entries(classified["file_format"])

    # Per-type outputs
    write_yaml_file(tables_entries, os.path.join(output_dir, "tables.yml"))
    write_yaml_file(views_entries, os.path.join(output_dir, "views.yml"))
    write_yaml_file(procedures_entries, os.path.join(output_dir, "procedures.yml"))
    write_yaml_file(tasks_entries, os.path.join(output_dir, "tasks.yml"))
    write_yaml_file(pipes_entries, os.path.join(output_dir, "pipes.yml"))
    write_yaml_file(stages_entries, os.path.join(output_dir, "stages.yml"))
    write_yaml_file(file_formats_entries, os.path.join(output_dir, "file_formats.yml"))

    # Global manifest with ALL objects (same structure)
    all_entries = (
        tables_entries
        + views_entries
        + procedures_entries
        + tasks_entries
        + pipes_entries
        + stages_entries
        + file_formats_entries
    )
    write_yaml_file(all_entries, os.path.join(output_dir, "all_objects.yml"))

    logger.info("All YAML manifests generated successfully.")
