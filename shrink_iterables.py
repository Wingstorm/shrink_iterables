from tools import print_log, clone_iterable, ShrinkTypeConflictError

def shrink_dicts(left:dict, right:dict, source_k:str="", is_printed:bool=False) -> dict:
    """
        Recursively merge two JSON-like dictionaries into a unified structure.

        This function is designed primarily for schema inference or structural merging
        of heterogeneous JSON documents. It merges nested dicts and lists in place while
        preserving types, resolving certain numeric conflicts, and logging merge actions
        for debugging or introspection.

        Behavior summary:
          • Keys present in only one dict are copied to the merged result.
          • Keys present in both dicts:
              - If one side is None, the non-None value is kept.
              - If both are dicts, they are merged recursively.
              - If both are lists, they are merged via `merge_list`.
              - If both are of the same scalar type, the left value is kept.
              - If one is int and the other float, result is treated as float.
              - Any other type conflict raises an Exception.
          • The function never mutates the input dictionaries.

        Args:
            left (dict): The base dictionary (values from here take precedence).
            right (dict): The dictionary to merge into `left`.
            source_k (str): Path identifier for logging (e.g. "root__nested__key").
            is_printed (bool, optional): If True, prints merge details for debugging.

        Returns:
            dict: A deep-merged dictionary representing the union of both inputs.

        Raises:
            Exception: On unresolvable type conflicts (other than int/float).

        Example:
            shrink_dicts({"a": 1, "b": {"x": [1]}, "d": 1.0},
                        {"b": {"x": [2, 3], "y":True}, "c": None, "d": 1}
                        ) -> {'a': 1, 'b': {'x': [1], 'y': True}, 'd': 1.0, 'c': None}

        ~~ For those who come after ~~
        """
    left = clone_iterable(left)

    for k in set(left) | set(right):

        new_source_k = f"{source_k}__{k}" if source_k else k

        if k not in right.keys():
            # in left and not in right
            print_log(f"{new_source_k} in left and not in right, nothing to do", is_printed)
        elif k not in left.keys():
            # in right and not in left
            print_log(f"{new_source_k} in right and not in left, adding it", is_printed)
            left[k] = clone_iterable(right[k])
        else:
            # Fields in both dicts
            if left[k] is None:
                # left is None
                print_log(f"{new_source_k} is None in left, we take the right value", is_printed)
                left[k] = right[k]
            elif right[k] is None:
                # right is None
                print_log(f"{new_source_k} is None in right, nothing to do", is_printed)
            else:
                left_type = type(left[k])
                right_type = type(right[k])
                if left_type != right_type:
                    # Type conflict
                    # If it's an int/float conflict, we keep a float
                    if (left_type == int and right_type == float) or (left_type == float and right_type == int):
                        print_log(
                            f"TYPE CONFLICT : {new_source_k} is ->{left_type.__name__}<- in left and ->{right_type.__name__}<- in right, we set it as a float",
                            is_printed)
                        left[k] = 33.33
                    else:
                        raise ShrinkTypeConflictError(
                            f"{new_source_k} is ->{left_type.__name__}<- in left and ->{right_type.__name__}<- in right")
                else:
                    if left_type == list:
                        print_log(f"{new_source_k} is list in both, merging them", is_printed)
                        left[k] = shrink_lists(left[k], right[k], new_source_k, is_printed)
                    elif left_type == dict:
                        print_log(f"{new_source_k} is dict in both, merging them", is_printed)
                        left[k] = shrink_dicts(left[k], right[k], new_source_k, is_printed)
                    else:
                        print_log(f"{new_source_k} in both dicts with same type, nothing to do", is_printed)
    return left


def shrink_lists(left:list, right:list, source_k:str="", is_printed:bool=False) -> list:
    """
        Merge two lists of JSON-like elements, preserving structural information.

        Lists are assumed to be homogeneous (same element type), as is typical in JSON.
        The function merges lists recursively or combines list contents depending on type.

        Behavior summary:
          • If one list is empty, the other is copied.
          • If element types differ:
              - If int vs float, returns a list with a float placeholder.
              - Otherwise, raises an Exception.
          • If elements are lists (nested lists), they are recursively merged via reduction.
          • If elements are dicts, all dicts in both lists are merged together into a single dict.
          • For scalar lists, the first element of `left` is kept as representative.

        Args:
            left (list): The base list (its structure is preferred).
            right (list): The list to merge into `left`.
            source_k (str): Path identifier for logging.
            is_printed (bool, optional): If True, prints merge details.

        Returns:
            list: A merged list consistent with JSON schema inference semantics.

        Raises:
            Exception: On incompatible element types.
        """

    if not left:
        # left is empty
        shrunk_list = clone_iterable(right)
    elif not right:
        # right is empty
        shrunk_list = clone_iterable(left)
    else:
        left_type = type(left[0])
        right_type = type(right[0])
        if left_type != right_type:
            # Type conflict
            # If it's an int/float conflict, we keep a float
            if (left_type == int and right_type == float) or (left_type == float and right_type == int):
                print_log(
                    f"TYPE CONFLICT : {source_k} first item is ->{left_type.__name__}<- in left and ->{right_type.__name__}<- in right, we set it as a list of float",
                    is_printed)
                shrunk_list = [33.33]
            else:
                raise ShrinkTypeConflictError(
                    f"{source_k} first item is ->{left_type.__name__}<- in left and ->{right_type.__name__}<- in right")
        elif left_type == list:
            shrunk_list = []
            for l in left + right:
                shrunk_list = shrink_lists(shrunk_list, l, source_k, is_printed)
            # shrunk_list = [shrink_lists(reduce(lambda l,r:shrink_lists(l, r, source_k, is_printed), left),
            #                             reduce(lambda l,r:shrink_lists(l, r, source_k, is_printed), right),
            #                             source_k, is_printed)]
            shrunk_list = [shrunk_list]
        elif left_type == dict:
            # We merge together all dicts in both lists
            print_log(f"{source_k} are dict lists, we merge them altogether", is_printed)
            # shrunk_list = [reduce(lambda l, r: shrink_dicts(l, r, source_k, is_printed), left + right)]
            shrunk_dict = {}
            for d in left + right:
                shrunk_dict = shrink_dicts(shrunk_dict, d, source_k, is_printed)
            shrunk_list = [shrunk_dict]
        else:
            print_log(f"{source_k} are {left_type.__name__} lists, only keeping the first element of left", is_printed)
            shrunk_list = left[:1]

    return shrunk_list
