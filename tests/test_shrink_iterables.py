from tools import ShrinkTypeConflictError
from shrink_iterables import shrink_dicts, shrink_lists


def test__shrink_dict__simple_dicts():
    left = {"a": 1, "b": {"x": [1]}, "d": 1.0}
    right = {"b": {"x": [2, 3], "y": True}, "c": None, "d": 1}

    expected_dict = {'a': 1, 'b': {'x': [1], 'y': True}, 'd': 33.33, 'c': None}
    assert shrink_dicts(left, right) == expected_dict


def test__shrink_dict__complex_dicts():
    left = {
        "only_in_left": 1,
        "none_in_left": None,
        "simple_field": "left_value",
        "nested_dict": {
            "a": 10,
            "b": None,
            "shared": {
                "x": 1,
                "y": 2
            }
        },
        "list_of_scalars": [1, 2, 3],
        "list_of_dicts": [
            {"id": 1, "value": "L"},
            {"id": 2, "value": "LL"}
        ],
        "list_of_lists": [
            [[1, 2], [2, 3]],
            [[1, 2], [2, 3]]
        ],
        "list_of_lists_of_dict": [[{1: 2}, {3: 4}]],
        "almost_type_conflict": 1,
        # "type_conflict": 123
    }

    right = {
        "only_in_right": 2,
        "none_in_right": None,
        "simple_field": "right_value",
        "nested_dict": {
            "a": None,  # left has value, right is None
            "b": 20,  # left is None, right has value
            "shared": {
                "x": 4,  # same value
                "z": 3  # new key
            }
        },
        "list_of_scalars": [4, 5],
        "list_of_dicts": [
            {"id": 2, "value": "R"},
            {"id": 3, "value": "RR", "value_2": "RRR"}
        ],
        "list_of_lists": [
            [[1, 2], [2, 3]],
            [[1, 2], [2, 3]]
        ],
        "list_of_lists_of_dict": [[{"toto": 2}, {3: 6.0}]],
        "almost_type_conflict": 1.0,
        # "type_conflict": "string_conflict"
    }

    expected_dict = {'only_in_left': 1, 'none_in_left': None, 'simple_field': 'left_value',
                     'nested_dict': {'a': 10, 'b': 20, 'shared': {'x': 1, 'y': 2, 'z': 3}}, 'list_of_scalars': [1],
                     'list_of_dicts': [{'id': 1, 'value': 'L', 'value_2': 'RRR'}], 'list_of_lists': [[[1]]],
                     'list_of_lists_of_dict': [[{1: 2, 3: 33.33, 'toto': 2}]], 'almost_type_conflict': 33.33,
                     'none_in_right': None, 'only_in_right': 2}

    assert shrink_dicts(left, right) == expected_dict


def test__shrink_dict__raise_type_conflict():
    left = {"a": 1, "b": {"x": [1]}, "d": 1.0}
    right = {"a": 5,"b": {"x": [True, False], "y": True}, "c": None, "d": 1}

    was_raised = False
    try:
        shrink_dicts(left, right)
    except ShrinkTypeConflictError:
        was_raised = True

    assert was_raised


def test__shrink_dict__type_conflict():
    left = {"a": 1, "b":[1.0], "c":{"d":1}}
    right = {"a": 1.0, "b":[1], "c":{"d":1.0}}

    expected_dict = {"a": 33.33, "b":[33.33], "c":{"d":33.33}}

    assert shrink_dicts(left, right) == expected_dict


def test__shrink_lists__lists_of_lists():
    assert shrink_lists([[True, False], [False]], [[False, True]]) == [[True]]


def test__shrink_lists__list_of_lists_of_dict():
    left = [
        [{"in_both": 1, "in_both_list": [True]}],
        [{"in_both": 5, "in_both_list_of_dict": [{"in_left": 4, "in_both": True}]}]
    ]
    right = [
        [{"in_both": 4, "only_right": None, "in_both_list": [True, False]}],
        [{"in_both": 7, "only_right": "a", "in_both_list_of_dict": [{"in_right": [8.5], "in_both": False}]}]
    ]

    expected_list = [[{'only_right': 'a', 'in_both': 1, 'in_both_list': [True],
                       'in_both_list_of_dict': [{'in_both': True, 'in_left': 4, 'in_right': [8.5]}]}]]

    assert shrink_lists(left, right) == expected_list