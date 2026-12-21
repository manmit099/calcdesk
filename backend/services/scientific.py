"""Safe scientific expression evaluator. Never executes arbitrary Python code."""
import ast
import math
import operator


class ScientificCalculationError(ValueError):
    pass


_BIN_OPS = {
    ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
    ast.Div: operator.truediv, ast.Pow: operator.pow, ast.Mod: operator.mod,
}
_UNARY_OPS = {ast.UAdd: operator.pos, ast.USub: operator.neg}
_FUNCTIONS = {
    name: getattr(math, name) for name in (
        "sqrt", "sin", "cos", "tan", "asin", "acos", "atan", "log",
        "log10", "exp", "factorial", "floor", "ceil", "fabs", "radians", "degrees",
    )
}
_FUNCTIONS.update({"abs": abs, "round": round})
_CONSTANTS = {"pi": math.pi, "e": math.e, "tau": math.tau}
_MAX_NODES = 80
_MAX_ABS_VALUE = 1e100


def evaluate_expression(expression: str, angle_mode: str = "DEG") -> float:
    if not isinstance(expression, str) or not expression.strip() or len(expression) > 250:
        raise ScientificCalculationError("Enter an expression containing 1–250 characters.")
    mode = angle_mode.upper()
    if mode not in {"DEG", "RAD"}:
        raise ScientificCalculationError("Angle mode must be DEG or RAD.")
    expression = expression.replace("×", "*").replace("÷", "/").replace("^", "**").replace("π", "pi")
    try:
        tree = ast.parse(expression, mode="eval")
        if sum(1 for _ in ast.walk(tree)) > _MAX_NODES:
            raise ScientificCalculationError("Expression is too complex.")
        result = float(_evaluate(tree.body, mode, 0))
        if not math.isfinite(result) or abs(result) > _MAX_ABS_VALUE:
            raise ScientificCalculationError("The result is outside the supported numeric range.")
        return result
    except ScientificCalculationError:
        raise
    except (SyntaxError, TypeError, ValueError, ZeroDivisionError, OverflowError, RecursionError) as exc:
        raise ScientificCalculationError("Invalid expression or mathematical domain.") from exc


def _evaluate(node, angle_mode: str, depth: int):
    if depth > 20:
        raise ScientificCalculationError("Expression is nested too deeply.")
    ev = lambda child: _evaluate(child, angle_mode, depth + 1)
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)) and not isinstance(node.value, bool):
        value = node.value
        if abs(value) > _MAX_ABS_VALUE:
            raise ScientificCalculationError("Number is too large.")
        return value
    if isinstance(node, ast.Name) and node.id in _CONSTANTS:
        return _CONSTANTS[node.id]
    if isinstance(node, ast.BinOp) and type(node.op) in _BIN_OPS:
        left, right = ev(node.left), ev(node.right)
        if isinstance(node.op, ast.Pow) and abs(right) > 1000:
            raise ScientificCalculationError("Exponent is too large (maximum absolute exponent: 1000).")
        value = _BIN_OPS[type(node.op)](left, right)
        if isinstance(value, complex) or (isinstance(value, (int, float)) and abs(value) > _MAX_ABS_VALUE):
            raise ScientificCalculationError("The result is outside the supported numeric range.")
        return value
    if isinstance(node, ast.UnaryOp) and type(node.op) in _UNARY_OPS:
        return _UNARY_OPS[type(node.op)](ev(node.operand))
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in _FUNCTIONS and not node.keywords:
        name = node.func.id
        if len(node.args) not in (1, 2) or (name not in {"log", "round"} and len(node.args) != 1):
            raise ScientificCalculationError(f"Invalid number of arguments for {name}().")
        args = [ev(arg) for arg in node.args]
        if name == "factorial":
            if args[0] < 0 or not float(args[0]).is_integer() or args[0] > 170:
                raise ScientificCalculationError("Factorial accepts whole numbers from 0 to 170.")
        if angle_mode == "DEG" and name in {"sin", "cos", "tan"}:
            args[0] = math.radians(args[0])
        if angle_mode == "DEG" and name in {"asin", "acos", "atan"}:
            return math.degrees(_FUNCTIONS[name](*args))
        return _FUNCTIONS[name](*args)
    raise ScientificCalculationError("Only supported arithmetic, constants and mathematical functions are allowed.")
