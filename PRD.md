# **Product Requirements Document (PRD): Adams Spectral Sequence Knowledge Graph & Research Assistant**

---

## **1. Overview**

The goal of this project is to create a **lightweight, queryable knowledge graph** that represents the **Adams spectral sequence (ASS)** and related data from **stable homotopy theory**, allowing mathematicians and students to interact with this data through natural language and structured queries.

The long-term vision is to build a **research assistant** that:

* Knows about known computations in the Adams spectral sequence (e.g. at the prime 2, Ext groups, differentials, permanent cycles, hidden extensions),
* Can cross-reference information across sources (e.g. Bruner–Rognes databases, SSeqCpp, and published papers),
* Supports reasoning and exploration (e.g. “What are all hidden extensions from stem 35 to 36?”),
* Integrates with visualization tools (e.g. interactive Adams charts).

This project emphasizes **cost-efficiency and modularity**, designed to be built and hosted cheaply by one researcher.

---

## **2. Motivation**

Mathematicians in algebraic topology often rely on **fragmented computational data** for the Adams spectral sequence.
Existing data sources include:

* **Bruner–Rognes Ext charts**,
* **Wayne Lin’s SSeqCpp project**,
* **Published tables and diagrams** in papers or TeX form.

However, there is currently **no unified, queryable structure** representing this information.
Researchers spend significant time manually cross-referencing:

* Which Ext classes support differentials,
* Where hidden extensions appear,
* How classes correspond across different primes or spectral sequences.

This project aims to fix that by building an integrated **knowledge graph** that can:

* Be queried programmatically or conversationally,
* Be extended over time with new data,
* Serve as a foundation for visualization, inference, and educational assistants.

---

## **3. Core Objectives**

| Priority  | Objective                              | Description                                                                                     |
| --------- | -------------------------------------- | ----------------------------------------------------------------------------------------------- |
| 🔹 High   | Build canonical knowledge graph schema | Unify data from disparate sources under a common model of classes, differentials, and relations |
| 🔹 High   | Ingest existing datasets               | Parse and normalize data from SSeqCpp, Bruner–Rognes, and related CSV / JSON / HTML sources     |
| 🔹 Medium | Build lightweight graph API            | Expose a simple query interface (local API, Python interface, or SQLite-backed GraphQL layer)   |
| 🔹 Medium | Add semantic layer                     | Enable natural language queries (e.g. “list all permanent cycles in filtration 3, stem ≤ 50”)   |
| 🔹 Low    | Add visualization layer                | Optional: use d3.js or React Flow to render interactive Adams charts                            |

---

## **4. Data Sources**

1. **Wayne Lin’s SSeqCpp**

   * Repo: [https://github.com/WayneLin92/SSeqCpp](https://github.com/WayneLin92/SSeqCpp)
   * Contains structured data describing elements, differentials, and charts for the Adams spectral sequence.
   * Can serve as the *primary structured data source*.

2. **SSeq Web Pages**

   * Example: [https://waynelin92.github.io/ss/kervaire.html](https://waynelin92.github.io/ss/kervaire.html)
   * Provides visualization and element annotations.
   * HTML scraping or embedded JSON may be needed.

3. **Zenodo Dataset**

   * DOI: [https://zenodo.org/records/14475507](https://zenodo.org/records/14475507)
   * Contains structured exports and JSON for SSeqCpp runs and related computations.

4. **Bruner–Rognes Ext Tables**

   * Classic computational dataset for Ext(A, F₂) and higher primes.
   * Usually distributed as text tables or PDF diagrams, but some datasets are digitized (e.g., Ext2).
   * Used to cross-check and expand data completeness.

5. **Additional (Optional)**

   * Published computations by Hill–Hopkins–Ravenel, Ravenel–Wilson, etc.
   * Custom user-entered data for specific spectral sequences (motivic, bo, etc.).

---

## **5. Idealized Unified Data Schema**

Below is the canonical schema that **all source data will be normalized into**.
The goal is a minimal, extensible representation of **spectral sequence elements, relations, and provenance.**

```yaml
# Adams Spectral Sequence Knowledge Graph Schema

Entity: Element
  id: string (unique, stable identifier)
  name: string (human-readable, e.g. "h_1", "h_2^2")
  bidegree:
    stem: int   # t - s
    filtration: int  # s
  prime: int
  spectral_sequence: string  # e.g., "Adams", "Adams–Novikov", "bo–ASS"
  representative: optional string  # optional name in Ext(A, F_p)
  tags: [string]  # e.g. ["permanent", "hidden-extension", "kervaire"]
  source: string  # e.g. "SSeqCpp", "Bruner–Rognes", "Manual"

Entity: Differential
  id: string
  source: Element.id
  target: Element.id
  type: string  # "d2", "d3", etc.
  page: int
  justification: string  # "proven", "empirical", "speculative"
  source_ref: string  # link to data source or publication

Entity: Extension
  id: string
  type: string  # "hidden", "multiplicative", etc.
  from: Element.id
  to: Element.id
  relation: string  # e.g. "h_1 * x = y"
  justification: string
  source_ref: string

Entity: Reference
  id: string
  title: string
  authors: [string]
  year: int
  link: string
  dataset_ref: [Element.id, Differential.id, ...]

Entity: Computation
  id: string
  spectral_sequence: string
  prime: int
  max_stem: int
  max_filtration: int
  elements: [Element.id]
  differentials: [Differential.id]
  extensions: [Extension.id]
  source: string
```

This schema can be serialized as JSON, YAML, or stored in a **graph database (Neo4j, ArangoDB, or SQLite-graphlite)**.

---

## **6. System Design**

### **6.1 Architecture Overview**

| Layer                          | Description                                                                            |
| ------------------------------ | -------------------------------------------------------------------------------------- |
| **Ingestion Layer**            | Python scripts or n8n pipelines to parse raw data from JSON, CSV, HTML, or PDF sources |
| **Normalization Layer**        | Convert all data to canonical schema and store in JSON / SQLite / Neo4j                |
| **Knowledge Graph API**        | Expose structured and semantic queries (GraphQL or local REST)                         |
| **Interface Layer (Optional)** | Web dashboard or conversational agent using LLM-based query expansion                  |

---

### **6.2 Query Examples**

| Example Natural Query                                           | Backend Equivalent                                                                   |
| --------------------------------------------------------------- | ------------------------------------------------------------------------------------ |
| “List all differentials on page 3 at the prime 2”               | `MATCH (d:Differential {page:3, prime:2}) RETURN d`                                  |
| “Show all elements in stem ≤ 40 that survive to E∞”             | filter Elements with no outgoing differential                                        |
| “What is the hidden extension from ρ³ to τ²h₁?”                 | query Extensions where from=ρ³ and type="hidden"                                     |
| “Which elements are related to the Kervaire invariant classes?” | filter Elements tagged with "kervaire" or linked to those in `kervaire.html` dataset |

---

## **7. Value and Expected Impact**

| Audience        | Value                                                                               |
| --------------- | ----------------------------------------------------------------------------------- |
| **Researchers** | Instant lookup of known Ext computations, differential patterns, and extension data |
| **Students**    | Interactive exploration of the Adams spectral sequence structure                    |
| **Developers**  | Structured foundation for visualizations and teaching tools                         |
| **Community**   | A unified, open dataset for computational homotopy theory                           |

Expected time savings:

* **Data lookup:** hours reduced to seconds
* **Cross-reference and consistency checks:** automated
* **Educational demos:** reusable visual graphs instead of static PDFs

---

## **8. Implementation Plan**

| Phase                  | Deliverable                           | Tools / Notes                          |
| ---------------------- | ------------------------------------- | -------------------------------------- |
| **Phase 1**            | Parse SSeqCpp data to JSON            | Python + regex or jq parsing           |
| **Phase 2**            | Normalize to canonical schema         | Pandas + custom mapping                |
| **Phase 3**            | Build local query interface           | SQLite + GraphQL or FastAPI            |
| **Phase 4 (optional)** | Add visualization                     | d3.js / React Flow (local)             |
| **Phase 5 (optional)** | Add LLM-based natural query interface | LlamaIndex / local embedding retriever |

---

## **9. Technical Notes**

* **Storage:** SQLite preferred for cost and portability.
* **Hosting:** Optional, can be run locally (no cloud costs).
* **Dependencies:** Python ≥3.9, Pandas, FastAPI, NetworkX or Neo4j driver.
* **Versioning:** Git + Semantic versioning of dataset.
* **Licensing:** Respect GPL for SSeqCpp and attribution for Bruner–Rognes.

---

## **10. Next Steps**

1. Prototype data ingestion from SSeqCpp JSON export.
2. Build schema validator.
3. Convert sample dataset (e.g. Adams at p=2, stems ≤ 60).
4. Implement query layer (SQLite + FastAPI).
5. Evaluate expansion to other sources.
6. Document results for thesis write-up.

