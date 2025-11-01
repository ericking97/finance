from typing import Any


def check_numeric(value: Any) -> bool:
    """Auxiliar method to check if a value is numeric

    :param value: Value to check
    :type value: Any

    :returns: Wheneverthe value is numeric or not
    :rtype: bool
    """
    if not isinstance(value, (int, float)) or isinstance(value, bool):
        return False
    return True


def compare_weight_equality(w1: float, w2: float, tol: float = 2.0) -> bool:
    """Compares if two weights are equal with a given tolerance

    :param w1: Weight 1
    :type w1: float

    :param w2: Weight 2
    :type w2: float

    :param tol: Tolerance (default 2.0)
    :type tol: float

    :returns: If the weights are equal
    :rtype: bool
    """
    lower_bound = w1 - tol
    upper_bound = w1 + tol
    if lower_bound <= w2 and w2 <= upper_bound:
        return True
    return False
