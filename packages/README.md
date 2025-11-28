Snowflake SQL Parser

The parser is a Python tool that scans a folder of SQL files and extracts Snowflake objects such as tables, views, procedures, tasks, pipes, stages, and file formats.
It also detects dependencies between objects and generates output files in a clean YAML structure.


What the tool does

Scans a folder and finds all .sql files

Detects created objects (tables, views, etc.)

Extracts references using SQLGlot

Generates YAML files following the Snowflake dependency format

Supports:
tables
views + materialized views
procedures
tasks
pipes
stages
file formats

Cleans and regenerates the output folder for each run
Includes automated pytest tests

Project Structure
packages/
  parser/
    src/
      file_scanner.py
      sql_parser.py
      yaml_generator.py
      utils.py
      main.py
    tests/
      test_file_scanner.py
      test_sql_parser.py
      test_yaml_generator.py
.output_parser/
logs/
snowflake/

How to run the parser
python -m packages.parser.src.main --input snowflake/

You can also choose another output folder:

python -m packages.parser.src.main --input snowflake/ --output my_output

Running tests
Tests are written using pytest.
pytest

Requirements
Install dependencies:

pip install -r requirements.txt


Key libraries:

sqlglot
pyyaml
pytest

Output Format

Each object type gets its own YAML file:

.output_parser/
   tables.yml
   views.yml
   procedures.yml
   tasks.yml
   pipes.yml
   stages.yml
   file_formats.yml
   all_objects.yml


Inside each file, the format looks like:

- file: tables/my_table.sql
  database: analytics
  schema: sales
  depends_on:
    - database: analytics
      schema: sales
      files: [tables/other_table.sql]