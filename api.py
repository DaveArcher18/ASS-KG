
import json
from fastapi import FastAPI

app = FastAPI(
    title="Adams Spectral Sequence Knowledge Graph API",
    description="An API for querying data about the Adams spectral sequence, based on computations from SSeqCpp.",
    version="0.1.0",
)

with open("knowledge_graph.json", "r") as f:
    data = json.load(f)

@app.get("/elements", summary="Get all elements", description="Retrieves a list of all elements in the Adams E2-page for the sphere spectrum (S0).")
def get_elements():
    return data["elements"]

@app.get("/differentials", summary="Get all differentials", description="Retrieves a list of all differentials in the Adams spectral sequence for S0.")
def get_differentials():
    return data["differentials"]

@app.get("/extensions", summary="Get all extensions", description="Retrieves a list of all multiplicative extensions.")
def get_extensions():
    return data["extensions"]

@app.get("/elements/{element_id}", summary="Get an element by ID", description="Retrieve a specific element by its unique ID.")
def get_element_by_id(element_id: str):
    for element in data["elements"]:
        if element["id"] == element_id:
            return element
    return {"error": "Element not found"}

@app.get("/elements/name/{name}", summary="Get elements by name", description="Find all elements with a given human-readable name (e.g., \"h_2\").")
def get_elements_by_name(name: str):
    return [element for element in data["elements"] if element["name"] == name]

@app.get("/elements/bidegree/{stem}/{filtration}", summary="Get elements by bidegree", description="Find all elements in a specific bidegree (s, t-s). For example, to find elements in bidegree (s=3, t-s=8), you would use `/elements/bidegree/8/3`.")
def get_elements_by_bidegree(stem: int, filtration: int):
    return [element for element in data["elements"] if element["bidegree"]["stem"] == stem and element["bidegree"]["filtration"] == filtration]
