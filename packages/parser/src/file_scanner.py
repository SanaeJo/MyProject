"""
File scanner module: collects all .sql files recursively.
"""

import os
from .utils import logger


def scan_sql_files(root_dir: str):
    """
    Walk the directory recursively and return a list of all SQL file paths.
    """
    logger.info(f"Scanning SQL files in: {root_dir}")

    sql_files = []
    for root, _, files in os.walk(root_dir):
        for file in files:
            if file.lower().endswith(".sql"):
                full_path = os.path.join(root, file)
                sql_files.append(full_path)

    sql_files.sort()
    logger.info(f"Found {len(sql_files)} SQL files.")
    return sql_files
