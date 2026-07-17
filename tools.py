from langchain_core.tools import tool
from sqlalchemy import inspect
from database_connection import db
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError


@tool
def list_tables() -> list[str]:
    """
        Return all user tables in the connected database.

    Call this tool before inspecting schemas if you do not already know which
    tables are relevant.

    Do not call this tool repeatedly unless the database connection has changed.
    """
    engine = db.get_engine()

    inspector = inspect(engine)

    return inspector.get_table_names()


@tool
def get_table_schema(table_names: list[str]) -> str:
    """
        Return schema information for one or more tables.

    The schema includes:
    - Columns
    - Data types
    - Primary keys
    - Foreign keys

    Use this tool only for tables that are relevant to the user's question.

    Avoid requesting schemas for every table in the database.
    """
    engine = db.get_engine()
    inspector = inspect(engine)

    result = []

    for table_name in table_names:
        # Skip tables that don't exist
        if table_name not in inspector.get_table_names():
            result.append(f"Table '{table_name}' does not exist.\n")
            continue

        columns = inspector.get_columns(table_name)
        primary_key = inspector.get_pk_constraint(table_name)
        foreign_keys = inspector.get_foreign_keys(table_name)

        result.append(f"Table: {table_name}")
        result.append("-" * 50)

        result.append("Columns:")
        for column in columns:
            result.append(
                f"  • {column['name']} | "
                f"Type: {column['type']} | "
                f"Nullable: {column['nullable']}"
            )

        if primary_key["constrained_columns"]:
            result.append(
                f"\nPrimary Key: {', '.join(primary_key['constrained_columns'])}"
            )

        if foreign_keys:
            result.append("\nForeign Keys:")
            for fk in foreign_keys:
                result.append(
                    f"  • {', '.join(fk['constrained_columns'])} "
                    f"-> {fk['referred_table']} "
                    f"({', '.join(fk['referred_columns'])})"
                )

        result.append("\n")

    return "\n".join(result)


@tool
def get_sample_data(
    table_names: list[str],
    limit: int = 5,
) -> str:
    """
    Return a small number of example rows from one or more tables.

    Use this tool only when the actual stored values are important for
    understanding the data (for example status values, category names,
    or date formats).

    Do not call this tool if the schema alone is sufficient.
    """
    engine = db.get_engine()

    result = []

    with engine.connect() as conn:
        for table_name in table_names:
            result.append(f"Table: {table_name}")
            result.append("-" * 50)

            try:
                query = text(f"SELECT * FROM {table_name} LIMIT {limit}")

                rows = conn.execute(query)
                data = rows.mappings().all()

                if not data:
                    result.append("No rows found.\n")
                    continue

                for idx, row in enumerate(data, start=1):
                    result.append(f"Row {idx}:")
                    for key, value in row.items():
                        result.append(f"  {key}: {value}")
                    result.append("")

            except Exception as e:
                result.append(f"Error: {str(e)}")

            result.append("\n")

    return "\n".join(result)


@tool
def execute_sql(query: str) -> dict:
    """
    Execute a read-only SQL query.

    Use this tool only after inspecting the relevant schema.

    Prefer writing a single SQL query that answers multiple related
    questions instead of executing many independent queries.

    If execution fails, analyze the error, correct the SQL,
    and retry.

    Returns:
        {
            "success": bool,
            "columns": list[str],
            "row_count": int,
            "rows": list[dict],
            "error": str | None
        }
    """
    engine = db.get_engine()

    try:
        with engine.connect() as conn:
            result = conn.execute(text(query))

            rows = result.mappings().all()

            return {
                "success": True,
                "columns": list(result.keys()),
                "row_count": len(rows),
                "rows": [dict(row) for row in rows],
                "error": None,
            }

    except SQLAlchemyError as e:
        return {
            "success": False,
            "columns": [],
            "row_count": 0,
            "rows": [],
            "error": str(e),
        }
