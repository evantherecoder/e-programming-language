
import ast
import operator
import sys

variables = {}

OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
}


def evaluate(node):
    if isinstance(node, ast.Constant):
        if isinstance(node.value, (str, int, float)):
            return node.value
        raise ValueError("Unsupported value")

    if isinstance(node, ast.Name):
        if node.id not in variables:
            raise ValueError(f"Unknown variable: {node.id}")
        return variables[node.id]

    if isinstance(node, ast.BinOp):
        op = OPERATORS.get(type(node.op))
        if op is None:
            raise ValueError("Unsupported operator")
        left = evaluate(node.left)
        right = evaluate(node.right)
        if isinstance(node.op, ast.Add):
            if isinstance(left, str) or isinstance(right, str):
                if not isinstance(left, str) or not isinstance(right, str):
                    raise ValueError("Cannot mix text and numbers")
        if isinstance(node.op, ast.Mult):
            if isinstance(left, str) or isinstance(right, str):
                raise ValueError("Text multiplication is not supported")
        result = op(left, right)
        if isinstance(result, (int, float)) and abs(result) > 10**100:
            raise ValueError("Number too large")
        return result

    if isinstance(node, ast.UnaryOp):
        if isinstance(node.op, ast.USub):
            return -evaluate(node.operand)
        if isinstance(node.op, ast.UAdd):
            return +evaluate(node.operand)

    raise ValueError("Invalid expression")


def run(filename):
    global variables
    variables = {}

    try:
        with open(filename, "r", encoding="utf-8") as file:
            lines = file.readlines()

        for line_number, original in enumerate(lines, 1):
            line = original.strip()

            if not line or line.startswith("#"):
                continue

            try:
                is_variable = line.startswith("let ")
                source = line[4:] if is_variable else line
                tree = ast.parse(source, mode="exec")

                if len(tree.body) != 1:
                    raise ValueError("One instruction per line")

                statement = tree.body[0]

                if is_variable:
                    if not isinstance(statement, ast.Assign):
                        raise ValueError("Expected variable assignment")
                    if len(statement.targets) != 1 or not isinstance(statement.targets[0], ast.Name):
                        raise ValueError("Invalid variable name")
                    name = statement.targets[0].id
                    if not name.isidentifier():
                        raise ValueError("Invalid variable name")
                    variables[name] = evaluate(statement.value)

                elif isinstance(statement, ast.Expr):
                    call = statement.value
                    if not isinstance(call, ast.Call):
                        raise ValueError("Expected output()")
                    if not isinstance(call.func, ast.Name) or call.func.id != "output":
                        raise ValueError("Only output() is supported")
                    if len(call.args) != 1 or call.keywords:
                        raise ValueError("output() requires exactly one argument")
                    print(evaluate(call.args[0]))

                else:
                    raise ValueError("Unsupported instruction")

            except Exception as error:
                raise RuntimeError(
                    f"Line {line_number}: {error}"
                ) from error

    except FileNotFoundError:
        print(f"E Error: File not found: {filename}")
    except Exception as error:
        print(f"E Error: {error}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("E Language v0.1")
        print("Usage: python e.py filename.e")
    else:
        print("E Language v0.1")
        run(sys.argv[1])
