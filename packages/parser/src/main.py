"""
Main CLI entry point for the Snowflake SQL Object Parser.

Usage:
    python -m packages.parser.src.main --input path/to/sql
"""

import argparse

from .file_scanner import scan_sql_files
from .sql_parser import parse_sql_file
from .yaml_generator import generate_manifests
from .utils import logger


def run():
    """
    Parse CLI arguments, run scanning, parsing, and YAML generation.
    """
    parser = argparse.ArgumentParser(description="Snowflake SQL Object Parser")
    parser.add_argument(
        "--input",
        required=True,
        help="Path to the root folder containing SQL files",
    )
    parser.add_argument(
        "--output",
        default=".output_parser",
        help="Output folder where YAML manifests will be generated",
    )

    args = parser.parse_args()

    input_path = args.input
    output_dir = args.output

    logger.info(f"Running parser with input={input_path}, output={output_dir}")
    print(f"📂 Scanning directory: {input_path}")

    sql_files = scan_sql_files(input_path)
    print(f"Found {len(sql_files)} SQL files. Parsing...")

    all_objects = []
    for file_path in sql_files:
        parsed = parse_sql_file(file_path)
        all_objects.extend(parsed)

    print(f"Detected {len(all_objects)} objects. Generating YAML manifests...")

    generate_manifests(all_objects, output_dir)

    print("✅ Parser completed. YAML files available in:", output_dir)
    logger.info("Parser finished successfully.")


if __name__ == "__main__":
    run()
