
import sqlite3
import json

def parse_monomial(mon_str, generators):
    parts = [int(p) for p in mon_str.split(',')]
    name = ""
    # Module monomials have an odd number of parts
    if len(parts) % 2 != 0:
        for i in range(0, len(parts) - 1, 2):
            gen_id = parts[i]
            power = parts[i+1]
            gen_name = generators.get(gen_id, f"x_{gen_id}")
            if power == 1:
                name += f"{gen_name} "
            else:
                name += f"{gen_name}^{power} "
        module_gen_id = parts[-1]
        module_gen_name = generators.get(module_gen_id, f"v_{module_gen_id}") or f"v_{module_gen_id}"
        name += module_gen_name
    # Ring monomials have an even number of parts
    else:
        for i in range(0, len(parts), 2):
            gen_id = parts[i]
            power = parts[i+1]
            gen_name = generators.get(gen_id, f"x_{gen_id}")
            if power == 1:
                name += f"{gen_name} "
            else:
                name += f"{gen_name}^{power} "
    return name.strip()


def get_elements(conn, generators, spectrum_name):
    cursor = conn.cursor()
    cursor.execute(f"SELECT id, mon, s, t FROM {spectrum_name}_AdamsE2_basis")
    elements = {}
    for row in cursor.fetchall():
        el_id, mon, s, t = row
        name = parse_monomial(mon, generators) if mon else generators.get(0, '1')
        elements[el_id] = {
            "id": f"{spectrum_name}_{el_id}",
            "name": name,
            "bidegree": {
                "stem": t - s,
                "filtration": s
            },
            "prime": 2,
            "spectral_sequence": "Adams",
            "source": "SSeqCpp"
        }
    return elements

def get_element_by_index(conn, s, t, index, spectrum_name):
    cursor = conn.cursor()
    cursor.execute(f"SELECT id FROM {spectrum_name}_AdamsE2_basis WHERE s = ? AND t = ? ORDER BY id", (s, t))
    rows = cursor.fetchall()
    if index < len(rows):
        return rows[index][0]
    return None

def get_differentials(conn, elements, generators, spectrum_name):
    cursor = conn.cursor()
    cursor.execute(f"SELECT s, t, base, diff, level FROM {spectrum_name}_AdamsE2_ss")
    differentials = []
    for row in cursor.fetchall():
        s, t, base_str, diff_str, level = row
        if diff_str is None or base_str is None:
            continue

        if level < 5000:
            r = level
            # d_r(diff) = base
            source_s = s - r
            source_t = t - (r - 1)
            target_s = s
            target_t = t

            base_indices = [int(i) for i in base_str.split(',')]
            diff_indices = [int(i) for i in diff_str.split(',')]

            for base_index in base_indices:
                for diff_index in diff_indices:
                    source_id = get_element_by_index(conn, source_s, source_t, diff_index, spectrum_name)
                    target_id = get_element_by_index(conn, target_s, target_t, base_index, spectrum_name)

                    if source_id is not None and target_id is not None:
                        differentials.append({
                            "id": f"d{r}_{spectrum_name}_{source_id}_to_{target_id}",
                            "source": f"{spectrum_name}_{source_id}",
                            "target": f"{spectrum_name}_{target_id}",
                            "type": f"d{r}",
                            "page": r,
                            "justification": "empirical",
                            "source_ref": "SSeqCpp"
                        })
        elif level > 5000 and level != 9000:
            r = 10000 - level
            # d_r(base) = diff
            source_s = s
            source_t = t
            target_s = s + r
            target_t = t + r - 1

            base_indices = [int(i) for i in base_str.split(',')]
            diff_indices = [int(i) for i in diff_str.split(',')]

            for base_index in base_indices:
                for diff_index in diff_indices:
                    source_id = get_element_by_index(conn, source_s, source_t, base_index, spectrum_name)
                    target_id = get_element_by_index(conn, target_s, target_t, diff_index, spectrum_name)

                    if source_id is not None and target_id is not None:
                        differentials.append({
                            "id": f"d{r}_{spectrum_name}_{source_id}_to_{target_id}",
                            "source": f"{spectrum_name}_{source_id}",
                            "target": f"{spectrum_name}_{target_id}",
                            "type": f"d{r}",
                            "page": r,
                            "justification": "empirical",
                            "source_ref": "SSeqCpp"
                        })

    return differentials


def get_extensions(conn, elements, generators, spectrum_name):
    cursor = conn.cursor()
    try:
        cursor.execute(f"SELECT rel, s, t FROM {spectrum_name}_AdamsE2_relations")
    except sqlite3.OperationalError:
        return []
    extensions = []
    for i, row in enumerate(cursor.fetchall()):
        rel_str, s, t = row
        products = rel_str.split(';')
        relation_name = ""
        involved_ids = set()
        for product in products:
            parts = [int(p) for p in product.split(',')]
            product_name = ""
            # Module relations have an odd number of parts
            if len(parts) % 2 != 0:
                for j in range(0, len(parts) - 1, 2):
                    gen_id = parts[j]
                    power = parts[j+1]
                    involved_ids.add(gen_id)
                    gen_name = generators.get(gen_id, f"x_{gen_id}")
                    if power == 1:
                        product_name += f"{gen_name} "
                    else:
                        product_name += f"{gen_name}^{power} "
                module_gen_id = parts[-1]
                involved_ids.add(module_gen_id)
                module_gen_name = generators.get(module_gen_id, f"v_{module_gen_id}") or f"v_{module_gen_id}"
                product_name += module_gen_name
            # Ring relations have an even number of parts
            else:
                for j in range(0, len(parts), 2):
                    gen_id = parts[j]
                    power = parts[j+1]
                    involved_ids.add(gen_id)
                    gen_name = generators.get(gen_id, f"x_{gen_id}")
                    if power == 1:
                        product_name += f"{gen_name} "
                    else:
                        product_name += f"{gen_name}^{power} "
            relation_name += f"{product_name.strip()} + "
        relation_name = relation_name.strip(" + ") + " = 0"
        
        extensions.append({
            "id": f"ext_{spectrum_name}_{i}",
            "type": "multiplicative",
            "relation": relation_name,
            "involved_ids": list(involved_ids),
            "justification": "empirical",
            "source_ref": "SSeqCpp"
        })

    return extensions

def main():
    # Connect to the new unified database
    unified_conn = sqlite3.connect("knowledge_graph.db")
    unified_cursor = unified_conn.cursor()

    # Create tables
    unified_cursor.execute("""
    CREATE TABLE IF NOT EXISTS elements (
        id TEXT PRIMARY KEY,
        name TEXT,
        stem INTEGER,
        filtration INTEGER,
        prime INTEGER,
        spectral_sequence TEXT,
        source TEXT,
        spectrum TEXT
    )
    """)
    unified_cursor.execute("""
    CREATE TABLE IF NOT EXISTS differentials (
        id TEXT PRIMARY KEY,
        source_id TEXT,
        target_id TEXT,
        page INTEGER,
        type TEXT,
        FOREIGN KEY (source_id) REFERENCES elements (id),
        FOREIGN KEY (target_id) REFERENCES elements (id)
    )
    """)
    unified_cursor.execute("""
    CREATE TABLE IF NOT EXISTS extensions (
        id TEXT PRIMARY KEY,
        type TEXT,
        relation TEXT,
        justification TEXT,
        source_ref TEXT
    )
    """)
    # (We will add tables for differentials and extensions later)

    with open("data/kervaire/ss.json", "r") as f:
        ss_data = json.load(f)

    # Process rings
    for ring in ss_data.get("rings", []):
        db_path = f"data/kervaire/{ring['path']}"
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        cursor.execute(f"SELECT id, name FROM {ring['name']}_AdamsE2_generators")
        generators = {row[0]: row[1] for row in cursor.fetchall()}
        
        cursor.execute(f"SELECT id, mon, s, t FROM {ring['name']}_AdamsE2_basis")
        for row in cursor.fetchall():
            el_id, mon, s, t = row
            name = parse_monomial(mon, generators) if mon else generators.get(0, '1')
            element_data = (
                f"{ring['name']}_{el_id}",
                name,
                t - s,
                s,
                2,
                "Adams",
                "SSeqCpp",
                ring['name']
            )
            unified_cursor.execute("INSERT OR REPLACE INTO elements VALUES (?, ?, ?, ?, ?, ?, ?, ?)", element_data)
        
        # Parse and insert differentials
        cursor.execute(f"SELECT s, t, base, diff, level FROM {ring['name']}_AdamsE2_ss")
        for row in cursor.fetchall():
            s, t, base_str, diff_str, level = row
            if diff_str is None or base_str is None or level == 9000:
                continue

            if level < 5000:
                r = level
                source_s, source_t = s - r, t - (r - 1)
                target_s, target_t = s, t
                source_indices, target_indices = [int(i) for i in diff_str.split(',')], [int(i) for i in base_str.split(',')]
            elif level > 5000:
                r = 10000 - level
                source_s, source_t = s, t
                target_s, target_t = s + r, t + r - 1
                source_indices, target_indices = [int(i) for i in base_str.split(',')], [int(i) for i in diff_str.split(',')]
            else:
                continue

            for source_index in source_indices:
                for target_index in target_indices:
                    source_id_row = conn.execute(f"SELECT id FROM {ring['name']}_AdamsE2_basis WHERE s = ? AND t = ? ORDER BY id LIMIT 1 OFFSET ?", (source_s, source_t, source_index)).fetchone()
                    target_id_row = conn.execute(f"SELECT id FROM {ring['name']}_AdamsE2_basis WHERE s = ? AND t = ? ORDER BY id LIMIT 1 OFFSET ?", (target_s, target_t, target_index)).fetchone()

                    if source_id_row and target_id_row:
                        source_id = f"{ring['name']}_{source_id_row[0]}"
                        target_id = f"{ring['name']}_{target_id_row[0]}"
                        diff_id = f"d{r}_{source_id}_to_{target_id}"
                        diff_data = (diff_id, source_id, target_id, r, f"d{r}")
                        unified_cursor.execute("INSERT OR REPLACE INTO differentials VALUES (?, ?, ?, ?, ?)", diff_data)

        # Parse and insert extensions
        try:
            cursor.execute(f"SELECT rel, s, t FROM {ring['name']}_AdamsE2_relations")
            for i, row in enumerate(cursor.fetchall()):
                rel_str, s, t = row
                products = rel_str.split(';')
                relation_name = ""
                for product in products:
                    parts = [int(p) for p in product.split(',')]
                    product_name = ""
                    for j in range(0, len(parts), 2):
                        gen_id = parts[j]
                        power = parts[j+1]
                        gen_name = generators.get(gen_id, f"x_{gen_id}")
                        if power == 1:
                            product_name += f"{gen_name} "
                        else:
                            product_name += f"{gen_name}^{power} "
                    relation_name += f"{product_name.strip()} + "
                relation_name = relation_name.strip(" + ") + " = 0"
                
                extension_data = (
                    f"ext_{ring['name']}_{i}",
                    "multiplicative",
                    relation_name,
                    "empirical",
                    "SSeqCpp"
                )
                unified_cursor.execute("INSERT OR REPLACE INTO extensions VALUES (?, ?, ?, ?, ?)", extension_data)
        except sqlite3.OperationalError:
            pass # No relations table for this spectrum

        conn.close()

    # We will add module processing back after confirming this works.

    unified_conn.commit()
    unified_conn.close()

if __name__ == "__main__":
    main()
