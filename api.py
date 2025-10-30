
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

@app.get("/elements", summary="Get all elements")
def get_elements():
    """Retrieves a list of all elements from the knowledge graph."""
    conn = get_db_connection()
    elements = conn.execute("SELECT * FROM elements").fetchall()
    conn.close()
    return elements

@app.get("/elements/{element_id}", summary="Get an element by ID")
def get_element_by_id(element_id: str):
    """Retrieve a specific element by its unique ID."""
    conn = get_db_connection()
    element = conn.execute("SELECT * FROM elements WHERE id = ?", (element_id,)).fetchone()
    conn.close()
    return element

@app.get("/differentials", summary="Get all differentials")
def get_differentials():
    """Retrieves a list of all differentials from the knowledge graph."""
    conn = get_db_connection()
    diffs = conn.execute("SELECT * FROM differentials").fetchall()
    conn.close()
    return diffs

@app.get("/differentials/page/{page}", summary="Get differentials by page")
def get_differentials_by_page(page: int):
    """Retrieves a list of all differentials on a specific page."""
    conn = get_db_connection()
    diffs = conn.execute("SELECT * FROM differentials WHERE page = ?", (page,)).fetchall()
    conn.close()
    return diffs

@app.get("/extensions", summary="Get all extensions")
def get_extensions():
    """Retrieves a list of all extensions from the knowledge graph."""
    conn = get_db_connection()
    exts = conn.execute("SELECT * FROM extensions").fetchall()
    conn.close()
    return exts

@app.get("/elements/permanent", summary="Get permanent cycles")
def get_permanent_cycles(page: int = 1000, spectrum: str = 'S0'):
    """Retrieves elements that are permanent cycles up to a given page for a specific spectrum."""
    conn = get_db_connection()
    query = """
        SELECT * FROM elements
        WHERE spectrum = ? AND id NOT IN (
            SELECT source_id FROM differentials WHERE page < ?
        )
    """
    elements = conn.execute(query, (spectrum, page)).fetchall()
    conn.close()
    return elements

@app.get("/differentials/targets", summary="Get targets of differentials")
def get_differential_targets(page: int = 2, spectrum: str = 'S0'):
    """Retrieves elements that are targets of differentials on a given page for a specific spectrum."""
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

