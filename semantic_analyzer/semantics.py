try:
    from semantic_analyzer.registry import resolve_compound
except ImportError:
    from registry import resolve_compound


class SemanticError(Exception):
    pass

class DimensionalError(SemanticError):
    pass

class StoichiometricError(SemanticError):
    pass


# Base SI 7-tuple
DIM_VECTORS = {
                #     L  M  Ti C Te  A  J
    "Dimensionless": (0, 0, 0, 0, 0, 0, 0),    # no physical unit
    "Length":        (1, 0, 0, 0, 0, 0, 0),     
    "Mass":          (0, 1, 0, 0, 0, 0, 0),    
    "Time":          (0, 0, 1, 0, 0, 0, 0),    
    "Temp":          (0, 0, 0, 0, 1, 0, 0),    
    "Amount":        (0, 0, 0, 0, 0, 1, 0),
    "Volume":        (3, 0, 0, 0, 0, 0, 0),     # volume = length^3
    "Pressure":      (-1, 1, -2, 0, 0, 0, 0),   # p = ma/d^2 or kg * (m/s^2) / m^2 -> kg / m * s^2 -> kg * m^-1 * s^-2
    "Energy":        (2, 1, -2, 0, 0, 0, 0),    
    "Dipole":        (1, 0, 1, 1, 0, 0, 0),
    "MolarMass":     (0, 1, 0, 0, 0, -1, 0),   # Mass / Amount (custom substances)
    "MolarEnergy":   (2, 1, -2, 0, 0, -1, 0),  # Energy / Amount (kj/mol) 
    "Data":          (0, 0, 0, 0, 0, 0, 0),    # memory (MB, GB)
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

DIM_NAMES = {vec: name for name, vec in DIM_VECTORS.items()}

DIM_UNITS = {}
for _unit, _dim_name in UNIT_DIMENSIONS.items():
    DIM_UNITS.setdefault(_dim_name, []).append(_unit)

def describe_dim(dim_vec, unit_lexeme=None):
    name = DIM_NAMES.get(dim_vec, str(dim_vec))
    if unit_lexeme: # got Temp ('Kelvin')
        return f"{name} ('{unit_lexeme}')" #
    units = DIM_UNITS.get(name, [])
    if units: # expected Energy (units: Joule, kJ, Hartree, eV, kcal/mol, kJ/mol)
        return f"{name} (units: {', '.join(units)})"
    return name

def dim_add(v1, v2): # multiplying physical quantities
    return tuple(a + b for a, b in zip(v1, v2))

def dim_sub(v1, v2): # dividing physical quantities
    return tuple(a - b for a, b in zip(v1, v2))

def dim_pow(v, power): # raising power; multiplies
    return tuple(a * power for a in v)

# descriptor
class CalxType:
    def __init__(self, base, dim=DIM_VECTORS["Dimensionless"], shape=None):
        self.base = base # float, int, bool etc)
        self.dim = dim # length, temp, etc)
        self.shape = shape # tuple sizes for tensors

# symbol table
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

    def check_assignment(self, target_type, value_type, got_unit=None):
        if target_type.base != value_type.base:
            raise SemanticError(
                f"Type mismatch: cannot assign '{value_type.base}' to '{target_type.base}'."
            )
        if target_type.dim != value_type.dim:
            expected_str = describe_dim(target_type.dim)
            got_str = describe_dim(value_type.dim, got_unit)
            raise DimensionalError(
                f"Dimensional mismatch in assignment: expected {expected_str}, got {got_str}."
            )

    # check binary operators, left.dim == right.dim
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

    # for unit converstions (temp.to(Celsius) or mw.to(g/mol))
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

    # . access 
    def check_mol_attribute(self, mol_entity, attr):
        if attr == "formula":
            return CalxType("String"), mol_entity.formula
        if attr == "molecular_weight":
            return CalxType("Float", dim=DIM_VECTORS["MolarMass"]), mol_entity.molecular_weight
        raise SemanticError(f"Type 'mol' has no attribute '.{attr}'.")

    # for einstein summation expressions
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

    # for mass and charge conservation; dapat balanced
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

    # for theory blocks
    def validate_theory(self, directives):
        for req in ("method", "basis"):
            if req not in directives or not directives[req].strip():
                raise SemanticError(f"theory block missing required directive '{req}'.")
        return True

    #  for HPC validation in task blocks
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

    # ==================================================
    # PARSE TREE SEMANTIC ANALYSIS
    # ==================================================

    # translates type_spec subtree into a CalxType
    def _type_from_node(self, type_node):
        toks = [t.lexeme for t in type_node.tokens()]
        if not toks:
            return CalxType("Unknown")
        base = toks[0]
        if base == "Float" and "[" in toks:
            dim_tokens = toks[toks.index("[") + 1 : toks.index("]")]
            dim = DIM_VECTORS.get(dim_tokens[0], DIM_VECTORS["Dimensionless"])
            i = 1
            while i + 1 < len(dim_tokens):
                op, rhs_name = dim_tokens[i], dim_tokens[i + 1]
                rhs_dim = DIM_VECTORS.get(rhs_name, DIM_VECTORS["Dimensionless"])
                dim = dim_add(dim, rhs_dim) if op == "*" else dim_sub(dim, rhs_dim)
                i += 2
            return CalxType("Float", dim=dim)
        return CalxType(base) # dimensionless default

    # for combined dimensional units (kj/kelvin)
    def _infer_init_unit_dim(self, init_node):
        toks = [t.lexeme for t in init_node.tokens()]
        unit_indices = [i for i, lex in enumerate(toks) if lex in UNIT_DIMENSIONS]
        if not unit_indices:
            return None, None

        i = unit_indices[0]
        dim = DIM_VECTORS[UNIT_DIMENSIONS[toks[i]]]
        parts = [toks[i]]
        i += 1

    # exp check 1
        if i + 1 < len(toks) and toks[i] == "^" and toks[i + 1].lstrip("-").isdigit():
            exp = int(toks[i + 1])
            dim = dim_pow(dim, exp)
            parts.append(f"^{exp}")
            i += 2

    # exp check 2
        while i + 1 < len(toks) and toks[i] in ("*", "/") and toks[i + 1] in UNIT_DIMENSIONS:
            op = toks[i]
            rhs_unit = toks[i + 1]
            rhs_dim = DIM_VECTORS[UNIT_DIMENSIONS[rhs_unit]]
            parts.append(f" {op} {rhs_unit}")
            i += 2

            if i + 1 < len(toks) and toks[i] == "^" and toks[i + 1].lstrip("-").isdigit():
                exp = int(toks[i + 1])
                rhs_dim = dim_pow(rhs_dim, exp)
                parts.append(f"^{exp}")
                i += 2

            dim = dim_add(dim, rhs_dim) if op == "*" else dim_sub(dim, rhs_dim)

        return dim, "".join(parts)

    # run semantic checks across a parsed ParseNode tree
    # main
    def analyze_tree(self, tree):
        try:
            from syntax_analyzer.domain_blocks import (
                read_reaction,
                read_task,
                read_theory,
                string_value,
            )
        except ImportError:
            from syntax_analyzer.domain_blocks import (
                read_reaction,
                read_task,
                read_theory,
                string_value,
            )

        errors = []
        checks = []

        # 1. Validate declarations and compound() calls
        for stmt in tree.find_all("identifier_stmt"):
            decl = stmt.find("declaration_rest")
            if decl is None:
                continue

            line = stmt.tokens()[0].line if stmt.tokens() else None
            first_id = stmt.children[0].token.lexeme
            type_node = decl.find("type_spec")
            calx_type = self._type_from_node(type_node) if type_node else CalxType("Unknown")

            # Collect all identifiers on the left (e.g., x, y, z: Float[Length])
            id_names = [first_id]
            id_list = decl.find("id_list")
            if id_list:
                id_names.extend(t.lexeme for t in id_list.tokens() if t.type == "IDENTIFIER")

            # Check if initialized with compound("...")
            resolved_mol = None
            init_node = decl.find("initializer")
            if init_node:
                call_node = init_node.find("call")
                if call_node and call_node.tokens() and call_node.tokens()[0].lexeme == "compound":
                    str_node = call_node.find("ordinary_string")
                    if str_node:
                        comp_name = string_value(str_node)
                        try:
                            resolved_mol = resolve_compound(comp_name)
                            checks.append((
                                "COMPOUND",
                                first_id,
                                True,
                                f"{comp_name} -> {resolved_mol.formula} ({resolved_mol.molecular_weight} g/mol)",
                            ))
                        except ValueError as e:
                            errors.append(("SemanticError", str(e), line))
                            checks.append(("COMPOUND", first_id, False, str(e)))

                # Check unit compatibility if a quantity literal is directly assigned
                if calx_type.base == "Float" and calx_type.dim != DIM_VECTORS["Dimensionless"]:
                    val_dim, unit_lex = self._infer_init_unit_dim(init_node)
                    if val_dim is not None:
                        try:
                            self.check_assignment(
                                calx_type,
                                CalxType("Float", dim=val_dim),
                                got_unit=unit_lex,
                            )
                        except SemanticError as e:
                            errors.append((type(e).__name__, str(e), line))
                            checks.append(("DIMENSION", first_id, False, str(e)))

            for name in id_names:
                try:
                    self.declare(name, calx_type, resolved_mol)
                except SemanticError as e:
                    errors.append((type(e).__name__, str(e), line))

        # 2. Validate reaction blocks
        for node in tree.find_all("reaction_block"):
            line = node.tokens()[0].line if node.tokens() else None
            data = read_reaction(node)
            try:
                self.validate_reaction(data["reactants"], data["products"])
                checks.append(("REACTION", data["name"], True, "Mass & charge conserved"))
            except (StoichiometricError, ValueError) as e:
                errors.append((type(e).__name__, str(e), line))
                checks.append(("REACTION", data["name"], False, str(e)))

        # 3. Validate theory blocks
        for node in tree.find_all("theory_block"):
            line = node.tokens()[0].line if node.tokens() else None
            data = read_theory(node)
            try:
                self.validate_theory(data["directives"])
                checks.append(("THEORY", data["name"], True, "Required directives valid"))
            except SemanticError as e:
                errors.append((type(e).__name__, str(e), line))
                checks.append(("THEORY", data["name"], False, str(e)))

        # 4. Validate task blocks
        for node in tree.find_all("task_block"):
            line = node.tokens()[0].line if node.tokens() else None
            data = read_task(node)
            try:
                self.validate_task(data["directives"])
                checks.append(("TASK", data["name"], True, "Hardware & memory specs valid"))
            except SemanticError as e:
                errors.append((type(e).__name__, str(e), line))
                checks.append(("TASK", data["name"], False, str(e)))

        return {
            "ok": len(errors) == 0,
            "errors": errors, # error type, msg, line no.
            "checks": checks, # pass/fail
            "symbols": self.symbols, # final symbol table
        }

    