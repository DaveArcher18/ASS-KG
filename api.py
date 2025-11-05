import sqlite3
import json
from fastapi import FastAPI
from enum import Enum
import functools
from pydantic import BaseModel
from typing import List, Any, Union

# Dynamically create an Enum for the spectrum names from the database
conn = sqlite3.connect("knowledge_graph.db")
cursor = conn.cursor()
spectra_from_db = cursor.execute("SELECT DISTINCT spectrum FROM elements ORDER BY spectrum").fetchall()
conn.close()
all_spectra_names = [row[0] for row in spectra_from_db]

SpectrumName = Enum("SpectrumName", {name: name for name in all_spectra_names})

# --- Pydantic Models for Structured Response ---
class DifferentialCoverage(BaseModel):
    max_stem: Union[int, None]
    max_filtration: Union[int, None]

class ExtensionCoverage(BaseModel):
    count: int

class Coverage(BaseModel):
    spectrum: str
    info: str
    differentials: DifferentialCoverage
    extensions: ExtensionCoverage

class PaginatedResponse(BaseModel):
    coverage: Coverage
    results: List[Any]

# --- API App ---
app = FastAPI(
    title="Adams Spectral Sequence Knowledge Graph API",
    description="""
An API for querying data about the Adams spectral sequence, based on computations from SSeqCpp.

**Important Note on Data Completeness:**

The completeness of the differential and extension data varies for each spectrum. When you query an endpoint with a specific spectrum, a `coverage` object will be returned detailing the extent of the available data for that spectrum.

The absence of a differential or extension in this database does **not** prove its non-existence.
""",
    version="1.3.0",
)

DB_PATH = "knowledge_graph.db"

def dict_factory(cursor, row):
    d = {}
    for idx, col in enumerate(cursor.description):
        d[col[0]] = row[idx]
    return d

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = dict_factory
    return conn

@functools.lru_cache()
def get_coverage_for_spectrum(spectrum_name: str) -> Coverage:
    """Analyzes and caches the data coverage for a single spectrum."""
    conn = get_db_connection()
    # Analyze Differentials
    query = """
        SELECT MAX(e.stem) as max_stem, MAX(e.filtration) as max_filtration
        FROM elements e
        JOIN differentials d ON e.id = d.source_id
        WHERE e.spectrum = ?
    """
    diff_result = conn.execute(query, (spectrum_name,)).fetchone()
    
    # Analyze Extensions
    ext_count = conn.execute("SELECT COUNT(*) as count FROM extensions WHERE spectrum = ?", (spectrum_name,)).fetchone()['count']
    conn.close()

    info_str = ""
    if diff_result["max_stem"] is not None:
        info_str += f"Differential data is present up to at least stem {diff_result['max_stem']}. "
    else:
        info_str += "No differential data found. "
    
    if ext_count > 0:
        info_str += f"{ext_count} extension relations are recorded."
    else:
        info_str += "No extension data found."

    return Coverage(
        spectrum=spectrum_name,
        info=info_str,
        differentials=DifferentialCoverage(max_stem=diff_result["max_stem"], max_filtration=diff_result["max_filtration"]),
        extensions=ExtensionCoverage(count=ext_count)
    )
@app.get("/elements", summary="Get Elements by Spectrum (Paginated)")
def get_elements(spectrum: SpectrumName = None, limit: int = 100, offset: int = 0):
    """Retrieves a paginated list of elements."""
    conn = get_db_connection()
    if spectrum:
        elements = conn.execute("SELECT * FROM elements WHERE spectrum = ? LIMIT ? OFFSET ?", (spectrum.value, limit, offset)).fetchall()
    else:
        elements = conn.execute("SELECT * FROM elements LIMIT ? OFFSET ?", (limit, offset)).fetchall()
    conn.close()
    return elements

@app.get("/elements/{element_id}", summary="Get Element by ID")
def get_element_by_id(element_id: str):
    """Retrieves a single element by its unique ID."""
    conn = get_db_connection()
    element = conn.execute("SELECT * FROM elements WHERE id = ?", (element_id,)).fetchone()
    conn.close()
    return element

@app.get("/differentials", summary="Get All Differentials by Spectrum (Paginated)", response_model=PaginatedResponse)
def get_differentials(spectrum: SpectrumName, limit: int = 100, offset: int = 0):
    """Retrieves a paginated list of all differentials for a given spectrum."""
    coverage_data = get_coverage_for_spectrum(spectrum.value)
    conn = get_db_connection()
    pattern = f"{spectrum.value}_%"
    diffs = conn.execute("SELECT * FROM differentials WHERE source_id LIKE ? LIMIT ? OFFSET ?", (pattern, limit, offset)).fetchall()
    conn.close()
    return PaginatedResponse(coverage=coverage_data, results=diffs)

@app.get("/differentials/page/{page}", summary="Get Differentials by Page and Spectrum")
def get_differentials_by_page(page: int, spectrum: SpectrumName, limit: int = 100, offset: int = 0):
    """Finds all differentials on a specific page for a given spectrum."""
    conn = get_db_connection()
    pattern = f"{spectrum.value}_%"
    diffs = conn.execute("SELECT * FROM differentials WHERE page = ? AND source_id LIKE ? LIMIT ? OFFSET ?", (page, pattern, limit, offset)).fetchall()
    conn.close()
    return diffs

@app.get("/extensions", summary="Get All Extensions by Spectrum (Paginated)", response_model=PaginatedResponse)
def get_extensions(spectrum: SpectrumName, limit: int = 100, offset: int = 0):
    """Retrieves a paginated list of all multiplicative extensions for a given spectrum."""
    coverage_data = get_coverage_for_spectrum(spectrum.value)
    conn = get_db_connection()
    exts = conn.execute("SELECT * FROM extensions WHERE spectrum = ? LIMIT ? OFFSET ?", (spectrum.value, limit, offset)).fetchall()
    conn.close()
    return PaginatedResponse(coverage=coverage_data, results=exts)

@app.get("/differentials/targets", summary="Get Targets of Differentials")
def get_differential_targets(page: int, spectrum: SpectrumName, limit: int = 100, offset: int = 0):
    """Finds all elements that are the target of a differential on a given page for a specific spectrum."""
    conn = get_db_connection()
    query = """
        SELECT t1.*
        FROM elements AS t1
        INNER JOIN differentials AS t2 ON t1.id = t2.target_id
        WHERE t2.page = ? AND t1.spectrum = ?
        LIMIT ? OFFSET ?
    """
    elements = conn.execute(query, (page, spectrum.value, limit, offset)).fetchall()
    conn.close()
    return elements