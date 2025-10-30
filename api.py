import sqlite3
from fastapi import FastAPI

app = FastAPI(
    title="Adams Spectral Sequence Knowledge Graph API",
    description="An API for querying the Adams spectral sequence knowledge graph.",
    version="1.0.0",
)

DB_PATH = "knowledge_graph.db"

def dict_factory(cursor, row):
    """Convert database rows into dictionaries."""
    d = {}
    for idx, col in enumerate(cursor.description):
        d[col[0]] = row[idx]
    return d

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = dict_factory
    return conn

@app.get("/elements", summary="Get All Elements (Paginated)")
def get_elements(limit: int = 100, offset: int = 0):
    """
    Retrieves a paginated list of all elements (classes) from the E2-page of the Adams spectral sequence for all parsed spectra.

    **How it works:** This endpoint queries the `elements` table in the `knowledge_graph.db`. It uses `LIMIT` and `OFFSET` for pagination to ensure efficient data retrieval, preventing timeouts by not loading the entire dataset at once.

    **SQL Query:**
    ```sql
    SELECT * FROM elements LIMIT ? OFFSET ?;
    ```
    """
    conn = get_db_connection()
    elements = conn.execute("SELECT * FROM elements LIMIT ? OFFSET ?", (limit, offset)).fetchall()
    conn.close()
    return elements

@app.get("/elements/{element_id}", summary="Get Element by ID")
def get_element_by_id(element_id: str):
    """
    Retrieves a single element by its unique, spectrum-prefixed ID (e.g., `S0_7`).

    **How it works:** This performs a fast, indexed lookup on the `elements` table using a `WHERE` clause on the primary key.

    **SQL Query:**
    ```sql
    SELECT * FROM elements WHERE id = ?;
    ```
    """
    conn = get_db_connection()
    element = conn.execute("SELECT * FROM elements WHERE id = ?", (element_id,)).fetchone()
    conn.close()
    return element

@app.get("/differentials", summary="Get All Differentials (Paginated)")
def get_differentials(limit: int = 100, offset: int = 0):
    """
    Retrieves a paginated list of all differentials (`d_r(x) = y`) from the knowledge graph.

    **How it works:** Queries the `differentials` table, using `LIMIT` and `OFFSET` for pagination.

    **SQL Query:**
    ```sql
    SELECT * FROM differentials LIMIT ? OFFSET ?;
    ```
    """
    conn = get_db_connection()
    diffs = conn.execute("SELECT * FROM differentials LIMIT ? OFFSET ?", (limit, offset)).fetchall()
    conn.close()
    return diffs

@app.get("/differentials/page/{page}", summary="Get Differentials by Page")
def get_differentials_by_page(page: int, limit: int = 100, offset: int = 0):
    """
    Finds all differentials occurring on a specific page `r` of the spectral sequence (e.g., `page=2` for all `d2`s).

    **How it works:** Filters the `differentials` table with a `WHERE` clause on the `page` column.

    **SQL Query:**
    ```sql
    SELECT * FROM differentials WHERE page = ? LIMIT ? OFFSET ?;
    ```
    """
    conn = get_db_connection()
    diffs = conn.execute("SELECT * FROM differentials WHERE page = ? LIMIT ? OFFSET ?", (page, limit, offset)).fetchall()
    conn.close()
    return diffs

@app.get("/extensions", summary="Get All Extensions (Paginated)")
def get_extensions(limit: int = 100, offset: int = 0):
    """
    Retrieves a paginated list of all multiplicative extension problems (e.g., `h_1 * h_2 = 0`) from the knowledge graph.

    **How it works:** Queries the `extensions` table, using `LIMIT` and `OFFSET` for pagination.

    **SQL Query:**
    ```sql
    SELECT * FROM extensions LIMIT ? OFFSET ?;
    ```
    """
    conn = get_db_connection()
    exts = conn.execute("SELECT * FROM extensions LIMIT ? OFFSET ?", (limit, offset)).fetchall()
    conn.close()
    return exts

@app.get("/differentials/targets", summary="Get Targets of Differentials")
def get_differential_targets(page: int = 2, spectrum: str = 'S0'):
    """
    Finds all elements that are the *target* of a differential on a given page for a given spectrum. This is useful for seeing what is 'hit' by differentials.

    **How it works:** This performs a relational query by joining the `elements` and `differentials` tables on the `target_id` and filtering by `page` and `spectrum`.

    **SQL Query:**
    ```sql
    SELECT t1.*
    FROM elements AS t1
    INNER JOIN differentials AS t2 ON t1.id = t2.target_id
    WHERE t2.page = ? AND t1.spectrum = ?;
    ```
    """
    conn = get_db_connection()
    query = """
        SELECT t1.*
        FROM elements AS t1
        INNER JOIN differentials AS t2 ON t1.id = t2.target_id
        WHERE t2.page = ? AND t1.spectrum = ?
    """
    elements = conn.execute(query, (page, spectrum)).fetchall()
    conn.close()
    return elements