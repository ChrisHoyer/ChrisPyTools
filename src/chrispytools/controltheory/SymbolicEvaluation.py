import numpy as np
import sympy


def _symbol(expression, name):
    """
    Return the symbol of `expression` called `name`.

    Sympy treats symbols with different assumptions (e.g. ``positive=True``) as
    different, so the symbol has to be taken from the expression itself.
    """
    name = getattr(name, "name", name)
    matches = [s for s in sympy.sympify(expression).free_symbols if s.name == name]
    if len(matches) > 1:
        raise ValueError(f"The expression has several different symbols named {name!r}")
    return matches[0] if matches else sympy.Symbol(name)


def Extract_Sympy_1Var(symbolic, eval_range, variable="s", evaluation="lambdify",
                       modules=("numpy", "sympy"), Heaviside_Value=0):
    """
    Evaluate a sympy expression of one variable over a range of values.

    Parameters
    ----------
    symbolic : sympy expression
        Expression to evaluate.
    eval_range : array_like or scalar
        Values of the variable, real or complex.
    variable : str or sympy.Symbol, optional
        Name of the variable.
    evaluation : {'lambdify', 'subs'}, optional
        ``lambdify`` is fast, ``subs`` evaluates every value with sympy and is
        more precise.
    modules : sequence of str, optional
        Modules used by :func:`sympy.lambdify`.
    Heaviside_Value : float, optional
        Value of the Heaviside function at its jump.

    Returns
    -------
    ndarray or scalar
        Values of the expression, same shape as `eval_range`.

    Raises
    ------
    ValueError
        If the expression contains other symbols than the variable.
    """
    symbolic = sympy.sympify(symbolic)
    variable = _symbol(symbolic, variable)
    unknown = symbolic.free_symbols - {variable}
    if unknown:
        raise ValueError(f"The expression has unknown symbols: {sorted(map(str, unknown))}")
    symbolic = symbolic.replace(sympy.Heaviside,
                                lambda arg, *_: sympy.Heaviside(arg, Heaviside_Value))

    values = np.asarray(eval_range)
    if values.dtype.kind in "iu":
        values = values.astype(float)

    def as_array(results):
        out = np.array(results, dtype=complex).reshape(values.shape)
        if not np.iscomplexobj(values) and np.all(out.imag == 0):
            out = out.real
        return out[()]

    if evaluation == "subs":
        return as_array([complex(symbolic.evalf(subs={variable: v.item()}))
                         for v in values.flat])
    if evaluation != "lambdify":
        raise ValueError("evaluation must be 'lambdify' or 'subs'")

    function = sympy.lambdify(variable, symbolic, modules=list(modules))
    try:
        out = np.asarray(function(values))
        if out.dtype == object:
            raise TypeError("not numeric")
        # a constant expression returns a single value
        return np.broadcast_to(out, values.shape).copy()[()]
    except (TypeError, ValueError, AttributeError):
        # not usable with arrays, evaluate value by value
        return as_array([complex(function(v.item())) for v in values.flat])


def Substitute_Datatype(symbolic_expression, datatype="Float", **assumptions):
    """
    Replace the numbers of an expression by symbols.

    Parameters
    ----------
    symbolic_expression : sympy expression
        Expression with numbers.
    datatype : str, optional
        Name of the sympy number type to replace, e.g. ``"Float"``,
        ``"Integer"`` or ``"Rational"``.
    **assumptions : dict
        Assumptions of the new symbols (default: ``real=True``).

    Returns
    -------
    [expression, mapping]
        New expression and a dict ``{symbol: number}``.
    """
    numbers = sorted(symbolic_expression.atoms(getattr(sympy, datatype)), key=sympy.default_sort_key)
    assumptions = assumptions or {"real": True}
    mapping = {sympy.Dummy(f"{datatype[0]}{i}", **assumptions): number
               for i, number in enumerate(numbers)}
    replace = {number: symbol for symbol, number in mapping.items()}
    return [symbolic_expression.xreplace(replace), mapping]


def ReSubstitute_Datatype(symbolic_expression, mapping):
    """
    Put the numbers back which :func:`Substitute_Datatype` replaced.

    Parameters
    ----------
    symbolic_expression : sympy expression
        Expression with placeholder symbols.
    mapping : dict
        Mapping returned by :func:`Substitute_Datatype`.

    Returns
    -------
    sympy expression
    """
    return symbolic_expression.xreplace(mapping)
