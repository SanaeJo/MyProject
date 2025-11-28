Snowflake SQL Parser

This project is a Python tool that scans a folder of SQL files and extracts Snowflake objects such as tables, views, procedures, tasks, pipes, stages, and file formats.
It also identifies dependencies between objects and generates clean YAML files following the Snowflake dependency structure.

What the tool does

Scans a folder and finds all .sql files

Detects created objects (tables, views, materialized views, etc.)

Extracts references and dependencies using SQLGlot

Generates structured YAML manifests

Cleans and regenerates the output folder on each run

Includes automated pytest tests

Project Structure
packages/
 └── parser/
      ├── src/
      │     ├── file_scanner.py
      │     ├── sql_parser.py
      │     ├── yaml_generator.py
      │     ├── utils.py
      │     └── main.py
      └── tests/
            ├── test_file_scanner.py
            ├── test_sql_parser.py
            └── test_yaml_generator.py

.output_parser/
logs/
snowflake/

How to run the parser
Basic usage
python -m packages.parser.src.main --input snowflake/

Optional: use a custom output folder
python -m packages.parser.src.main --input snowflake/ --output my_output

Running Tests

Tests are written using pytest.

pytest

Notes

The output folder is recreated each time the parser runs.

YAML files follow the required Snowflake dependency formatting.

The project structure is designed to be CI/CD friendly.

Contribution

Contributions and improvements are welcome.
