"""
database.py
-----------
Loads the cleaned PharmaLens dataset into a local SQLite database
and executes the analytical SQL queries from analysis.sql.
"""

import os
import sqlite3
import pandas as pd


def load_data_to_sqlite(csv_path: str, db_path: str, table_name: str = "pharma_sales") -> int:
    """
    Read the cleaned CSV file and load it into a SQLite table.
    Returns the number of rows inserted.
    """
    df = pd.read_csv(csv_path)

    # Connect to SQLite (creates the .db file if it does not exist)
    with sqlite3.connect(db_path) as conn:
        df.to_sql(table_name, conn, if_exists="replace", index=False)

    return len(df)


def run_analysis_queries(db_path: str, sql_path: str) -> list[tuple[str, pd.DataFrame]]:
    """
    Parse and run each SQL query in analysis.sql against the SQLite database.
    Returns a list of (query_title, result_dataframe).
    """
    with open(sql_path, "r", encoding="utf-8") as f:
        sql_content = f.read()

    # Split the SQL file into individual statements separated by semicolons
    raw_statements = [stmt.strip() for stmt in sql_content.split(";") if stmt.strip()]
    results = []

    with sqlite3.connect(db_path) as conn:
        for idx, stmt in enumerate(raw_statements, start=1):
            # Extract the first comment line as a readable title if available
            lines = [line.strip() for line in stmt.splitlines() if line.strip()]
            title = f"Query {idx}"
            for line in lines:
                if line.startswith("-- ") and not line.startswith("-- ==="):
                    title = line.lstrip("- ").strip()
                    break

            # Execute only if the statement contains a SELECT/WITH query
            non_comment_lines = [l for l in lines if not l.startswith("--")]
            if not non_comment_lines:
                continue

            result_df = pd.read_sql_query(stmt, conn)
            results.append((title, result_df))

    return results


def main():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    csv_path = os.path.join(base_dir, "data", "cleaned_pharma_data.csv")
    db_path = os.path.join(base_dir, "pharmalens.db")
    sql_path = os.path.join(base_dir, "analysis.sql")

    if not os.path.exists(csv_path):
        raise FileNotFoundError(f"Cleaned dataset not found at {csv_path}. Run clean_data.py first.")

    row_count = load_data_to_sqlite(csv_path, db_path)
    print("=" * 65)
    print(f"Loaded {row_count} cleaned records into SQLite: {db_path}")
    print("=" * 65)

    query_results = run_analysis_queries(db_path, sql_path)
    for title, df_res in query_results:
        print(f"\n--- {title} ---")
        print(df_res.to_string(index=False))


if __name__ == "__main__":
    main()
