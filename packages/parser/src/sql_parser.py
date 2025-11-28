"""
SQL parser module: extracts objects and dependencies from SQL using regex + SQLGlot.
"""

import re
import sqlglot
from sqlglot import exp

from .utils import logger, normalize_identifier


# ---------------------------------------
# REGEX FOR OBJECT CREATION
# ---------------------------------------

CREATE_OBJECT_REGEX = re.compile(
    r"""
    create\s+(or\s+replace\s+)?  
    (?:(temporary|transient|secure|materialized)\s+)?  
    (table|view|materialized\s+view|stage|pipe|task|procedure|file\s+format)
    \s+([a-zA-Z0-9_."]+)
    """,
    re.IGNORECASE | re.VERBOSE,
)


def split_full_name(full_name: str):
    full_name = normalize_identifier(full_name)
    parts = full_name.split(".")

    if len(parts) == 3:
        return parts[0], parts[1], parts[2]
    if len(parts) == 2:
        return None, parts[0], parts[1]
    return None, None, parts[0]


# ---------------------------------------
# EXTRACT CREATED OBJECTS
# ---------------------------------------

def extract_created_objects(sql: str):
    objects = []

    for match in CREATE_OBJECT_REGEX.finditer(sql):
        obj_type = match.group(3).lower().replace(" ", "_")
        name_raw = match.group(4)

        db, schema, name = split_full_name(name_raw)

        objects.append({
            "type": obj_type,
            "database": db,
            "schema": schema,
            "name": name,
        })

        logger.info(f"Object detected: {obj_type} - {name}")

    return objects


# ---------------------------------------
# EXTRACT REFERENCES (SQLGlot)
# ---------------------------------------

def extract_references(sql: str):
    refs = []

    try:
        trees = sqlglot.parse(sql, read="snowflake")
    except Exception as e:
        logger.warning(f"SQLGlot error: {e}")
        return refs

    for tree in trees:
        for table in tree.find_all(exp.Table):
            db = normalize_identifier(table.catalog)
            schema = normalize_identifier(table.db)
            name = normalize_identifier(table.name)

            refs.append({
                "database": db,
                "schema": schema,
                "name": name
            })

    return refs


# ---------------------------------------
# PARSE A SINGLE SQL FILE
# ---------------------------------------

def parse_sql_file(path: str):
    logger.info(f"Parsing SQL file: {path}")

    with open(path, "r") as f:
        raw_sql = f.read()

    statements = [s.strip() for s in raw_sql.split(";") if s.strip()]
    results = []

    for stmt in statements:
        created = extract_created_objects(stmt)
        if not created:
            continue

        refs = extract_references(stmt)

        for obj in created:
            dependencies = []

            for ref in refs:
                # skip self-reference
                if ref["name"] == obj["name"]:
                    continue

                dependencies.append({
                    "database": ref["database"],
                    "schema": ref["schema"],
                    "files": [f"{obj['type']}s/{ref['name']}.sql"]
                })

            results.append({
                "file": f"{obj['type']}s/{obj['name']}.sql",
                "type": obj["type"],
                "database": obj["database"],
                "schema": obj["schema"],
                "depends_on": dependencies,
            })

    return results
