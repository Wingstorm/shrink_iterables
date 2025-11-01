def print_log(s, is_printed=False) -> None:
    """
        Conditionally prints a message, typically used for debug logs.

        Parameters
        ----------
        s : str
            The message to print.
        is_printed : bool, optional
            Whether to actually print the message (default is False).

        Notes
        -----
        This function allows you to easily enable or disable logging output
        across functions without altering the logic.
        """
    if is_printed:
        print(s)

def clone_iterable(it):
    """
    Recursively clones JSON-like iterables (dicts and lists) without using deepcopy.

    Parameters
    ----------
    it : any
        The input object to clone. Typically, a `dict`, `list`, or a primitive type
        (int, float, str, bool, None).

    Returns
    -------
    any
        A deep copy of the input object, where nested dictionaries and lists
        are recursively duplicated.

    Notes
    -----
    - Designed as a lightweight alternative to `copy.deepcopy` for JSON-compatible data.
    - Non-container types (like numbers or strings) are returned as-is since they are immutable.
    - This function assumes that `it` does not contain custom classes or cyclic references.
    """
    if isinstance(it, dict):
        return {k: clone_iterable(v) for k, v in it.items()}
    elif isinstance(it, list):
        return [clone_iterable(x) for x in it]
    else:
        return it

class ShrinkTypeConflictError(Exception):
    """
    Exception raised when a merge operation encounters an unsolvable type conflict.

    Attributes
    ----------
    message : str
        Explanation of the error.
    source_key : str
        Optional path of the key in the JSON structure where the conflict occurred.
    """
    def __init__(self, message):
        super().__init__(message)