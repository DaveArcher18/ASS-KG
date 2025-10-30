# Adams Spectral Sequence Knowledge Graph & Research Assistant

This project provides a queryable knowledge graph of Adams spectral sequence data, sourced from the computations of Wayne Lin's SSeqCpp project. It is designed to be a research assistant for mathematicians working in stable homotopy theory.

## How it Works

The project consists of three main components:

1.  **Parser (`parser.py`):** This script reads the many raw SQLite databases from the [Zenodo dataset](https://zenodo.org/records/14475507). It processes, normalizes, and unifies this data into a single, clean SQLite database.
2.  **Knowledge Graph Database (`knowledge_graph.db`):** This is a single SQLite database file that acts as the project's central source of truth. It contains `elements` and `differentials` tables with clean, queryable data.
3.  **API (`api.py`):** A FastAPI server that connects to the `knowledge_graph.db`. It exposes endpoints that run efficient SQL queries to retrieve data, making it fast and memory-efficient.

## What it Does

This project allows you to:

*   **Access Adams spectral sequence data programmatically:** The API provides a simple way to query for elements and differentials.
*   **Explore the structure of the Adams spectral sequence:** The relational database structure allows for powerful queries to explore connections between elements.
*   **Verify computations:** The data can be used to verify known computations and explore new ones.

## Getting Started

This guide will walk you through setting up the project, from data download to running the API.

1.  **Download and Prepare Data:**

    The knowledge graph is built from a dataset not included in this repository. You must download it first.

    *   Download the `kervaire_database.zip` file from Zenodo: [https://zenodo.org/records/14475507](https://zenodo.org/records/14475507)
    *   Create a `data` directory in the root of this project.
    *   Move the downloaded `kervaire_database.zip` into the `data` directory and unzip it. Your `data` directory should now contain a `kervaire` folder with many `.db` files.

2.  **Set up the Environment (only needs to be done once):**

    ```bash
    conda create --name ass-kg python=3.9 -y
    pip install -r requirements.txt
    ```

3.  **Activate the Environment (do this every time you start a new terminal session):**

    ```bash
    conda activate ass-kg
    ```

4.  **Build the Knowledge Graph Database:**

    This command runs the parser, which reads all the raw `.db` files from the `data/` directory and builds the single, unified `knowledge_graph.db` file.

    ```bash
    python3 parser.py
    ```

5.  **Start the API Server:**

    This command will start the server and occupy your terminal to log requests. It will not open a browser window automatically.
    
    ```bash
    uvicorn api:app --host 127.0.0.1 --port 8000
    ```

## Accessing the API

With the server running in your terminal, open a new web browser window and navigate to the API endpoints.

*   **Interactive Documentation:** The best way to start is by visiting [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs). This page provides a complete, interactive overview of all available API endpoints.

*   **Example Queries:** You can also try these examples by pasting them into your browser's address bar:
    *   **Get element `S0_7`:** [http://127.0.0.1:8000/elements/S0_7](http://127.0.0.1:8000/elements/S0_7)
    *   **Get all d2 differentials:** [http://127.0.0.1:8000/differentials/page/2](http://127.0.0.1:8000/differentials/page/2)

This tool can save researchers hours of manual data lookup and cross-referencing, allowing them to focus on the more creative aspects of their work.