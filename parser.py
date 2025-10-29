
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
        for product in products:
            parts = [int(p) for p in product.split(',')]
            product_name = ""
            # Module relations have an odd number of parts
            if len(parts) % 2 != 0:
                for j in range(0, len(parts) - 1, 2):
                    gen_id = parts[j]
                    power = parts[j+1]
                    gen_name = generators.get(gen_id, f"x_{gen_id}")
                    if power == 1:
                        product_name += f"{gen_name} "
                    else:
                        product_name += f"{gen_name}^{power} "
                module_gen_id = parts[-1]
                module_gen_name = generators.get(module_gen_id, f"v_{module_gen_id}") or f"v_{module_gen_id}"
                product_name += module_gen_name
            # Ring relations have an even number of parts
            else:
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
        
        extensions.append({
            "id": f"ext_{spectrum_name}_{i}",
            "type": "multiplicative",
            "relation": relation_name,
            "justification": "empirical",
            "source_ref": "SSeqCpp"
        })

    return extensions

def main():
    with open("data/kervaire/ss.json", "r") as f:
        ss_data = json.load(f)

    all_elements = []
    all_differentials = []
    all_extensions = []

    for ring in ss_data["rings"]:
        db_path = f"data/kervaire/{ring['path']}"
        conn = sqlite3.connect(db_path)
        
        cursor = conn.cursor()
        cursor.execute(f"SELECT id, name FROM {ring['name']}_AdamsE2_generators")
        generators = {row[0]: row[1] for row in cursor.fetchall()}
        
        elements = get_elements(conn, generators, ring['name'])
        differentials = get_differentials(conn, elements, generators, ring['name'])
        extensions = get_extensions(conn, elements, generators, ring['name'])

        all_elements.extend(elements.values())
        all_differentials.extend(differentials)
        all_extensions.extend(extensions)

        conn.close()

    for module in ss_data["modules"]:
        db_path = f"data/kervaire/{module['path']}"
        conn = sqlite3.connect(db_path)
        
        cursor = conn.cursor()
        # For modules, we need generators from the ring it is over
        ring_generators = {}
        for ring in ss_data["rings"]:
            if ring["name"] == module["over"]:
                ring_db_path = f"data/kervaire/{ring['path']}"
                ring_conn = sqlite3.connect(ring_db_path)
                ring_cursor = ring_conn.cursor()
                ring_cursor.execute(f"SELECT id, name FROM {ring['name']}_AdamsE2_generators")
                ring_generators = {row[0]: row[1] for row in ring_cursor.fetchall()}
                ring_conn.close()

        cursor.execute(f"SELECT id, name FROM {module['name']}_AdamsE2_generators")
        module_generators = {row[0]: row[1] for row in cursor.fetchall()}
        
        elements = get_elements(conn, module_generators, module['name'])
        differentials = get_differentials(conn, elements, module_generators, module['name'])
        extensions = get_extensions(conn, elements, {**ring_generators, **module_generators}, module['name'])

        all_elements.extend(elements.values())
        all_differentials.extend(differentials)
        all_extensions.extend(extensions)

        conn.close()


    output = {
        "elements": all_elements,
        "differentials": all_differentials,
        "extensions": all_extensions
    }

    with open("knowledge_graph.json", "w") as f:
        json.dump(output, f, indent=2)

if __name__ == "__main__":
    main()
