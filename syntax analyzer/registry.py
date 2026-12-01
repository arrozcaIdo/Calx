import json
import os

_REGISTRY_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "registry.json")

with open(_REGISTRY_PATH, "r", encoding="utf-8") as f:
    _DATA = json.load(f)

ELEMENTS = _DATA["elements"]
COMPOUNDS = _DATA["compounds"]


class MoleculeEntity:
    def __init__(self, name, atom_counts, smiles, charge=0):
        self.name = name
        self.atom_counts = atom_counts
        self.smiles = smiles
        self.charge = charge

    @property
    def formula(self):
        parts = []
        counts = dict(self.atom_counts)
        if "C" in counts:
            c_cnt = counts.pop("C")
            parts.append("C" + (str(c_cnt) if c_cnt > 1 else ""))
            if "H" in counts:
                h_cnt = counts.pop("H")
                parts.append("H" + (str(h_cnt) if h_cnt > 1 else ""))
        for elem in sorted(counts.keys()):
            cnt = counts[elem]
            parts.append(elem + (str(cnt) if cnt > 1 else ""))
        return "".join(parts)

    @property
    def molecular_weight(self):
        total = 0.0
        for el, cnt in self.atom_counts.items():
            total += ELEMENTS[el]["atomic_mass"] * cnt
        return round(total, 4)


def parse_formula_string(formula):
    if not formula:
        raise ValueError("Empty chemical formula.")
    counts = {}
    i = 0
    n = len(formula)
    while i < n:
        ch = formula[i]
        if not ("A" <= ch <= "Z"):
            raise ValueError(f"Malformed chemical formula: '{formula}'")
        elem = ch
        i += 1
        if i < n and ("a" <= formula[i] <= "z"):
            elem += formula[i]
            i += 1
        if elem not in ELEMENTS:
            raise ValueError(f"Unknown chemical element '{elem}' in '{formula}'")
        num_str = ""
        while i < n and ("0" <= formula[i] <= "9"):
            num_str += formula[i]
            i += 1
        counts[elem] = counts.get(elem, 0) + (int(num_str) if num_str else 1)
    return counts


def resolve_compound(identifier):
    key = identifier.strip().lower()
    if key in COMPOUNDS:
        entry = COMPOUNDS[key]
        return MoleculeEntity(
            name=identifier,
            atom_counts=parse_formula_string(entry["formula"]),
            smiles=entry["smiles"],
            charge=entry.get("charge", 0),
        )
    counts = parse_formula_string(identifier.strip())
    return MoleculeEntity(name=identifier, atom_counts=counts, smiles=identifier, charge=0)