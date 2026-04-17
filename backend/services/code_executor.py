import ast
import os
import tempfile
import base64
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
import math
from concurrent.futures import ProcessPoolExecutor, TimeoutError as FuturesTimeoutError
from dataclasses import dataclass
from typing import Optional


ALLOWED_MODULES = {
    "pandas", "pd", "numpy", "np",
    "matplotlib", "matplotlib.pyplot", "plt",
    "seaborn", "sns", "math",
}

BANNED_NAMES = {
    "__import__", "exec", "eval", "compile",
    "open", "os", "sys", "subprocess", "shutil",
    "pathlib", "socket", "requests", "urllib",
    "importlib", "globals", "locals", "breakpoint",
}


class SecurityError(Exception):
    pass


@dataclass
class ExecutionResult:
    data: Optional[pd.DataFrame]
    plot_base64: Optional[str]
    error: Optional[str]


def validate_ast(code: str):
    try:
        tree = ast.parse(code)
    except SyntaxError as e:
        raise SecurityError(f"Syntax error in generated code: {e}")

    for node in ast.walk(tree):
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            module = None
            if isinstance(node, ast.ImportFrom):
                module = node.module or ""
            elif isinstance(node, ast.Import):
                for alias in node.names:
                    module = alias.name
                    if module.split(".")[0] not in ALLOWED_MODULES:
                        raise SecurityError(f"Import of '{module}' is not allowed")
                continue
            if module and module.split(".")[0] not in ALLOWED_MODULES:
                raise SecurityError(f"Import of '{module}' is not allowed")

        if isinstance(node, ast.Name) and node.id in BANNED_NAMES:
            raise SecurityError(f"Use of '{node.id}' is not allowed")

        if isinstance(node, ast.Attribute) and node.attr in BANNED_NAMES:
            raise SecurityError(f"Access to '.{node.attr}' is not allowed")

        if isinstance(node, ast.Attribute) and node.attr.startswith("__"):
            raise SecurityError(f"Access to dunder attribute '.{node.attr}' is not allowed")


def _run_code(code: str, df_dict: dict, df_columns: list, dtypes: dict, plot_dir: str) -> dict:
    """Run in a separate process for isolation."""
    import pandas as pd
    import numpy as np
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import seaborn as sns
    import math

    df = pd.DataFrame(df_dict)
    # Restore dtypes
    for col, dtype_str in dtypes.items():
        try:
            if "datetime" in dtype_str:
                df[col] = pd.to_datetime(df[col])
        except Exception:
            pass

    plot_path = os.path.join(plot_dir, "result_plot.png")

    _real_import = __builtins__.__import__ if hasattr(__builtins__, '__import__') else __import__
    _allowed_roots = {"pandas", "numpy", "matplotlib", "seaborn", "math"}

    def safe_import(name, globals=None, locals=None, fromlist=(), level=0):
        if name.split(".")[0] in _allowed_roots:
            return _real_import(name, globals, locals, fromlist, level)
        raise ImportError(f"Import of '{name}' is not allowed")

    safe_globals = {
        "__builtins__": {
            "__import__": safe_import,
            "len": len, "range": range, "list": list, "dict": dict,
            "str": str, "int": int, "float": float, "bool": bool,
            "sorted": sorted, "enumerate": enumerate, "zip": zip,
            "min": min, "max": max, "sum": sum, "abs": abs, "round": round,
            "True": True, "False": False, "None": None,
            "isinstance": isinstance, "type": type, "tuple": tuple, "set": set,
            "map": map, "filter": filter, "reversed": reversed, "any": any, "all": all,
            "ValueError": ValueError, "TypeError": TypeError, "KeyError": KeyError,
            "print": lambda *a, **k: None,  # no-op print
        },
        "pd": pd, "np": np, "plt": plt, "sns": sns, "math": math,
        "df": df,
    }
    safe_locals = {}

    # Change to plot dir so savefig writes there
    orig_dir = os.getcwd()
    os.chdir(plot_dir)
    try:
        exec(code, safe_globals, safe_locals)
    finally:
        os.chdir(orig_dir)
        plt.close("all")

    result = safe_locals.get("result", safe_globals.get("result"))

    result_dict = None
    if isinstance(result, pd.DataFrame):
        result_dict = result.head(100).to_dict(orient="records")
    elif isinstance(result, pd.Series):
        result_dict = result.head(100).reset_index().to_dict(orient="records")
    elif result is not None:
        result_dict = [{"result": str(result)}]

    plot_b64 = None
    if os.path.exists(plot_path):
        with open(plot_path, "rb") as f:
            plot_b64 = base64.b64encode(f.read()).decode()

    return {"data": result_dict, "plot_base64": plot_b64}


async def execute_code(code: str, df: pd.DataFrame) -> ExecutionResult:
    validate_ast(code)

    with tempfile.TemporaryDirectory() as plot_dir:
        df_dict = df.to_dict(orient="list")
        dtypes = {col: str(df[col].dtype) for col in df.columns}

        try:
            with ProcessPoolExecutor(max_workers=1) as executor:
                future = executor.submit(
                    _run_code, code, df_dict, list(df.columns), dtypes, plot_dir
                )
                result = future.result(timeout=15)
        except FuturesTimeoutError:
            return ExecutionResult(data=None, plot_base64=None, error="Code execution timed out (15s limit)")
        except SecurityError as e:
            return ExecutionResult(data=None, plot_base64=None, error=str(e))
        except Exception as e:
            return ExecutionResult(data=None, plot_base64=None, error=f"Execution error: {str(e)}")

    data = None
    if result["data"]:
        data = pd.DataFrame(result["data"])

    return ExecutionResult(
        data=data,
        plot_base64=result["plot_base64"],
        error=None,
    )
