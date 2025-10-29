# Adams Spectral Sequence Knowledge Graph & Research Assistant

This project provides a queryable knowledge graph of Adams spectral sequence data, sourced from the computations of Wayne Lin's SSeqCpp project. It is designed to be a research assistant for mathematicians working in stable homotopy theory.

## How it Works

The project consists of three main components:

1.  **Parser (`parser.py`):** This script reads the SQLite databases from the [Zenodo dataset](https://zenodo.org/records/14475507), which contain the raw computational data for various spectra. It parses this data, transforms it into a unified JSON format, and saves it as `knowledge_graph.json`.
2.  **Knowledge Graph (`knowledge_graph.json`):** This is the unified JSON file containing all the parsed data for elements, differentials, and extensions, conforming to the schema defined in `schema.json`.
3.  **API (`api.py`):** A FastAPI server that exposes the knowledge graph through a REST API. This allows for easy querying of the data.

## What it Does

This project allows you to:

*   **Access Adams spectral sequence data programmatically:** The API provides a simple way to query for elements, differentials, and extensions.
*   **Explore the structure of the Adams spectral sequence:** The data is structured in a way that makes it easy to explore relationships between different elements.
*   **Verify computations:** The data can be used to verify known computations and explore new ones.

## Getting Started

1.  **Set up the environment (only needs to be done once):**

    ```bash
    conda create --name ass-kg python=3.9 -y
    pip install -r requirements.txt
    ```

2.  **Activate the environment (do this every time you start a new terminal session):**

    ```bash
    conda activate ass-kg
    ```

3.  **Run the parser (only needs to be done once, or when the data source changes):**

    ```bash
    python3 parser.py
    ```

4.  **Start the API server:**

    ```bash
    uvicorn api:app --host 127.0.0.1 --port 8000
    ```

## Accessing the API

Once the API server is running, you can explore it directly in your browser:

*   **Interactive Documentation:** The best way to start is by visiting [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs). This page provides a complete, interactive overview of all available API endpoints. You can see the expected parameters, read descriptions, and even execute queries directly from the browser.

*   **Example Queries:** You can also try these examples by clicking the links or pasting them into your browser's address bar:
    *   **Get `h_2`:** [http://127.0.0.1:8000/elements/name/h_2](http://127.0.0.1:8000/elements/name/h_2)
    *   **Get elements in bidegree (s=3, t-s=8):** [http://127.0.0.1:8000/elements/bidegree/8/3](http://127.0.0.1:8000/elements/bidegree/8/3)

This tool can save researchers hours of manual data lookup and cross-referencing, allowing them to focus on the more creative aspects of their work.
