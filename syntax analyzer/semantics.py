from registry import resolve_compound


class SemanticError(Exception):
    pass


class DimensionalError(SemanticError):
    pass


class StoichiometricError(SemanticError):
    pass


# Base SI 7-tuple: (Length, Mass, Time, Current, Temp, Amount, LuminousIntensity)
DIM_VECTORS = {
    "Dimensionless": (0, 0, 0, 0, 0, 0, 0),
    "Length":        (1, 0, 0, 0, 0, 0, 0),
    "Mass":          (0, 1, 0, 0, 0, 0, 0),
    "Time":          (0, 0, 1, 0, 0, 0, 0),
    "Temp":          (0, 0, 0, 0, 1, 0, 0),
    "Amount":        (0, 0, 0, 0, 0, 1, 0),
    "Volume":        (3, 0, 0, 0, 0, 0, 0),
    "Pressure":      (-1, 1, -2, 0, 0, 0, 0),
    "Energy":        (2, 1, -2, 0, 0, 0, 0),
    "Dipole":        (1, 0, 1, 1, 0, 0, 0),
    "MolarMass":     (0, 1, 0, 0, 0, -1, 0),   # Mass / Amount
    "MolarEnergy":   (2, 1, -2, 0, 0, -1, 0),  # Energy / Amount
    "Data":          (0, 0, 0, 0, 0, 0, 0),
}

UNIT_DIMENSIONS = {
    "m": "Length", "km": "Length", "cm": "Length", "nm": "Length", "Angstrom": "Length",
    "kg": "Mass", "g": "Mass", "mg": "Mass",
    "s": "Time", "fs": "Time", "ps": "Time", "ns": "Time",
    "Kelvin": "Temp", "Celsius": "Temp",
    "mol": "Amount", "mmol": "Amount",
    "L": "Volume", "mL": "Volume",
    "Pa": "Pressure", "bar": "Pressure", "atm": "Pressure",
    "Joule": "Energy", "kJ": "Energy", "Hartree": "Energy", "eV": "Energy",
    "Debye": "Dipole",
    "kcal/mol": "Energy", "kJ/mol": "Energy",
    "GB": "Data", "MB": "Data",
}


def dim_add(v1, v2):
    return tuple(a + b for a, b in zip(v1, v2))


def dim_sub(v1, v2):
    return tuple(a - b for a, b in zip(v1, v2))


def dim_pow(v, power):
    return tuple(a * power for a in v)


class CalxType:
    def __init__(self, base, dim=DIM_VECTORS["Dimensionless"], shape=None):
        self.base = base
        self.dim = dim
        self.shape = shape


class SemanticAnalyzer:
    def __init__(self):
        self.symbols = {}

    def declare(self, name, calx_type, value=None):
        if name in self.symbols:
            raise SemanticError(f"Identifier '{name}' is already declared in this scope.")
        self.symbols[name] = (calx_type, value)

    def lookup(self, name):
        if name not in self.symbols:
            raise SemanticError(f"Undeclared identifier '{name}'.")
        return self.symbols[name]

    def check_assignment(self, target_type, value_type):
        if target_type.base != value_type.base:
            raise SemanticError(
                f"Type mismatch: cannot assign '{value_type.base}' to '{target_type.base}'."
            )
        if target_type.dim != value_type.dim:
            raise DimensionalError(
                f"Dimensional mismatch in assignment: expected {target_type.dim}, got {value_type.dim}."
            )

    def check_binary_op(self, op, left, right, right_literal_val=None):
        if op in ("+", "-"):
            if left.dim != right.dim:
                raise DimensionalError(
                    f"Cannot apply '{op}' to incompatible dimensions {left.dim} and {right.dim}."
                )
            return CalxType(left.base, dim=left.dim)

        if op == "*":
            return CalxType("Float", dim=dim_add(left.dim, right.dim))

        if op == "/":
            return CalxType("Float", dim=dim_sub(left.dim, right.dim))

        if op == "^":
            if right.dim != DIM_VECTORS["Dimensionless"]:
                raise DimensionalError("Exponent in '^' must be strictly dimensionless.")
            if not isinstance(right_literal_val, int):
                raise DimensionalError("Dimensional exponentiation requires an integer power.")
            return CalxType("Float", dim=dim_pow(left.dim, right_literal_val))

        if op == "@":
            if not left.shape or not right.shape or len(left.shape) != 2 or len(right.shape) != 2:
                raise SemanticError("Operator '@' requires two 2D Matrix operands.")
            if left.shape[1] != right.shape[0]:
                raise SemanticError(
                    f"Matrix dimension mismatch: ({left.shape[0]}x{left.shape[1]}) @ ({right.shape[0]}x{right.shape[1]})."
                )
            return CalxType(
                "Matrix",
                dim=dim_add(left.dim, right.dim),
                shape=(left.shape[0], right.shape[1]),
            )

        raise SemanticError(f"Unsupported binary operator '{op}'.")

    def check_unit_projection(self, expr_type, target_unit):
        target_dim = self._resolve_unit_expr_dim(target_unit)
        if expr_type.dim != target_dim:
            raise DimensionalError(
                f"Cannot project dimension {expr_type.dim} to incompatible unit '{target_unit}' {target_dim}."
            )
        return expr_type

    def _resolve_unit_expr_dim(self, unit_expr):
        unit_expr = unit_expr.strip()
        if unit_expr in UNIT_DIMENSIONS:
            return DIM_VECTORS[UNIT_DIMENSIONS[unit_expr]]
        if "/" in unit_expr:
            num, den = unit_expr.split("/", 1)
            return dim_sub(self._resolve_unit_expr_dim(num), self._resolve_unit_expr_dim(den))
        if "^" in unit_expr:
            base, exp = unit_expr.split("^", 1)
            return dim_pow(self._resolve_unit_expr_dim(base), int(exp.strip()))
        raise SemanticError(f"Unknown target unit '{unit_expr}' in .to() projection.")

    def check_mol_attribute(self, mol_entity, attr):
        if attr == "formula":
            return CalxType("String"), mol_entity.formula
        if attr == "molecular_weight":
            return CalxType("Float", dim=DIM_VECTORS["MolarMass"]), mol_entity.molecular_weight
        raise SemanticError(f"Type 'mol' has no attribute '.{attr}'.")

    def check_contract(self, indices, operands):
        if "->" not in indices:
            raise SemanticError(f"Invalid contract indices '{indices}': missing '->' projection.")
        lhs, rhs = [part.strip() for part in indices.split("->", 1)]
        subscripts = [s.strip() for s in lhs.split(",")]

        if len(subscripts) != len(operands):
            raise SemanticError(
                f"contract() expected {len(subscripts)} tensor operand(s), got {len(operands)}."
            )

        index_sizes = {}
        result_dim = DIM_VECTORS["Dimensionless"]

        for idx_str, op_type in zip(subscripts, operands):
            shape = op_type.shape or ()
            if len(idx_str) != len(shape):
                raise SemanticError(
                    f"Tensor rank mismatch for index '{idx_str}': expected rank {len(idx_str)}, got shape {shape}."
                )
            for ch, size in zip(idx_str, shape):
                if ch in index_sizes and index_sizes[ch] != size:
                    raise SemanticError(
                        f"Contracted index '{ch}' dimension mismatch: {index_sizes[ch]} vs {size}."
                    )
                index_sizes[ch] = size
            result_dim = dim_add(result_dim, op_type.dim)

        out_shape = tuple(index_sizes[ch] for ch in rhs if ch in index_sizes)
        out_base = "Float" if len(out_shape) == 0 else ("Vector" if len(out_shape) == 1 else "Matrix")
        return CalxType(out_base, dim=result_dim, shape=out_shape or None)

    def validate_reaction(self, reactants, products):
        lhs_atoms = {}
        rhs_atoms = {}
        lhs_charge = 0
        rhs_charge = 0

        for coeff, name in reactants:
            mol = resolve_compound(name)
            lhs_charge += coeff * mol.charge
            for elem, count in mol.atom_counts.items():
                lhs_atoms[elem] = lhs_atoms.get(elem, 0) + coeff * count

        for coeff, name in products:
            mol = resolve_compound(name)
            rhs_charge += coeff * mol.charge
            for elem, count in mol.atom_counts.items():
                rhs_atoms[elem] = rhs_atoms.get(elem, 0) + coeff * count

        if lhs_atoms != rhs_atoms:
            raise StoichiometricError(
                f"Conservation of Mass violated: reactants {lhs_atoms} != products {rhs_atoms}."
            )
        if lhs_charge != rhs_charge:
            raise StoichiometricError(
                f"Conservation of Charge violated: reactants ({lhs_charge}) != products ({rhs_charge})."
            )
        return True

    def validate_theory(self, directives):
        for req in ("method", "basis"):
            if req not in directives or not directives[req].strip():
                raise SemanticError(f"theory block missing required directive '{req}'.")
        return True

    def validate_task(self, directives):
        for req in ("scheduler", "cpus", "memory"):
            if req not in directives:
                raise SemanticError(f"task block missing required directive '{req}'.")
        if not isinstance(directives["cpus"], int) or directives["cpus"] <= 0:
            raise SemanticError("task 'cpus' directive must be a positive Integer.")

        mem_str = str(directives["memory"]).strip()
        if not (mem_str.endswith("MB") or mem_str.endswith("GB")):
            raise DimensionalError("task 'memory' directive must have dimension Data (e.g., 64 GB, 512 MB).")
        num_part = mem_str[:-2].strip()
        if not num_part or not num_part.replace(".", "", 1).isdigit():
            raise DimensionalError("task 'memory' directive requires a valid numeric value before MB/GB.")
        return True