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
            gen_name = generators.get(gen_id, f"x_{{{gen_id}}}")
            if power == 1:
                name += f"{gen_name} "
            else:
                name += f"{gen_name}^{{{power}}}" 
        module_gen_id = parts[-1]
        module_gen_name = generators.get(module_gen_id, f"v_{{{module_gen_id}}}") or f"v_{{{module_gen_id}}}"
        name += module_gen_name
    # Ring monomials have an even number of parts
    else:
        for i in range(0, len(parts), 2):
            gen_id = parts[i]
            power = parts[i+1]
            gen_name = generators.get(gen_id, f"x_{{{gen_id}}}")
            if power == 1:
                name += f"{gen_name} "
            else:
                name += f"{gen_name}^{{{power}}}" 
    return name.strip()

def main():
    # Connect to the new unified database
    unified_conn = sqlite3.connect("knowledge_graph.db")
    unified_cursor = unified_conn.cursor()

    # Create tables
    unified_cursor.execute("DROP TABLE IF EXISTS elements")
    unified_cursor.execute("DROP TABLE IF EXISTS differentials")
    unified_cursor.execute("DROP TABLE IF EXISTS extensions")

    unified_cursor.execute("""
    CREATE TABLE elements (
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
    CREATE TABLE differentials (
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
    CREATE TABLE extensions (
        id TEXT PRIMARY KEY,
        type TEXT,
        relation TEXT,
        justification TEXT,
        source_ref TEXT,
        spectrum TEXT
    )
    """)

    with open("data/kervaire/ss.json", "r") as f:
        ss_data = json.load(f)

    # Process rings only, for the demo
    for ring in ss_data.get("rings", []):
        db_path = f"data/kervaire/{ring['path']}"
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        cursor.execute(f"SELECT id, name FROM {ring['name']}_AdamsE2_generators")
        generators = {row[0]: row[1] for row in cursor.fetchall()}
        
        # Elements
        cursor.execute(f"SELECT id, mon, s, t FROM {ring['name']}_AdamsE2_basis")
        for row in cursor.fetchall():
            el_id, mon, s, t = row
            name = parse_monomial(mon, generators) if mon else generators.get(0, '1')
            element_data = (f"{ring['name']}_{el_id}", name, t - s, s, 2, "Adams", "SSeqCpp", ring['name'])
            unified_cursor.execute("INSERT OR REPLACE INTO elements VALUES (?, ?, ?, ?, ?, ?, ?, ?)", element_data)

        # Differentials
        try:
            cursor.execute(f"SELECT s, t, base, diff, level FROM {ring['name']}_AdamsE2_ss")
            for row in cursor.fetchall():
                s, t, base_str, diff_str, level = row
                if diff_str is None or base_str is None or level == 9000:
                    continue
                
                r, source_indices, target_indices = (0, [], [])
                if level < 5000:
                    r, source_indices, target_indices = level, [int(i) for i in diff_str.split(',')], [int(i) for i in base_str.split(',')]
                    source_s, source_t, target_s, target_t = s - r, t - (r - 1), s, t
                elif level > 5000:
                    r, source_indices, target_indices = 10000 - level, [int(i) for i in base_str.split(',')], [int(i) for i in diff_str.split(',')]
                    source_s, source_t, target_s, target_t = s, t, s + r, t + r - 1
                else:
                    continue

                for src_idx in source_indices:
                    for tgt_idx in target_indices:
                        source_id_row = conn.execute(f"SELECT id FROM {ring['name']}_AdamsE2_basis WHERE s = ? AND t = ? ORDER BY id LIMIT 1 OFFSET ?", (source_s, source_t, src_idx)).fetchone()
                        target_id_row = conn.execute(f"SELECT id FROM {ring['name']}_AdamsE2_basis WHERE s = ? AND t = ? ORDER BY id LIMIT 1 OFFSET ?", (target_s, target_t, tgt_idx)).fetchone()
                        if source_id_row and target_id_row:
                            source_id, target_id = f"{ring['name']}_{source_id_row[0]}", f"{ring['name']}_{target_id_row[0]}"
                            diff_id = f"d{r}_{source_id}_to_{target_id}"
                            unified_cursor.execute("INSERT OR REPLACE INTO differentials VALUES (?, ?, ?, ?, ?)", (diff_id, source_id, target_id, r, f"d{r}"))
        except sqlite3.OperationalError:
            pass # No ss table

        # Extensions
        try:
            cursor.execute(f"SELECT rel, s, t FROM {ring['name']}_AdamsE2_relations")
            for i, row in enumerate(cursor.fetchall()):
                rel_str, s, t = row
                relation_name = ""
                for product in rel_str.split(';'):
                    parts = [int(p) for p in product.split(',')]
                    product_name = ""
                    for j in range(0, len(parts), 2):
                        gen_id, power = parts[j], parts[j+1]
                        gen_name = generators.get(gen_id, f"x_{{{gen_id}}}")
                        product_name += f"{gen_name}^{{{power}}}" if power > 1 else f"{gen_name} "
                    relation_name += f"{product_name.strip()} + "
                relation_name = relation_name.strip(" + ") + " = 0"
                ext_data = (f"ext_{ring['name']}_{i}", "multiplicative", relation_name, "empirical", "SSeqCpp", ring['name'])
                unified_cursor.execute("INSERT OR REPLACE INTO extensions VALUES (?, ?, ?, ?, ?, ?)", ext_data)
        except sqlite3.OperationalError:
            pass
        conn.close()

    unified_conn.commit()
    unified_conn.close()

if __name__ == "__main__":
    main()