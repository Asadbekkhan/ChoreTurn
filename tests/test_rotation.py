from app.services.rotation import calculate_assignments

def test_rotation_week_zero():
    assert calculate_assignments([1, 2, 3], [10, 20, 30], 0) == [
        {"member_id": 1, "chore_id": 10},
        {"member_id": 2, "chore_id": 20},
        {"member_id": 3, "chore_id": 30},
    ]

def test_rotation_week_one():
    assert calculate_assignments([1, 2, 3], [10, 20, 30], 1) == [
        {"member_id": 1, "chore_id": 20},
        {"member_id": 2, "chore_id": 30},
        {"member_id": 3, "chore_id": 10},
    ]

def test_rotation_week_two():
    assert calculate_assignments([1, 2, 3], [10, 20, 30], 2) == [
        {"member_id": 1, "chore_id": 30},
        {"member_id": 2, "chore_id": 10},
        {"member_id": 3, "chore_id": 20},
    ]


def test_rotation_handles_more_members_than_chores():
    assignments = calculate_assignments([1, 2, 3], [10, 20], 0)
    assert assignments == [
        {"member_id": 1, "chore_id": 10},
        {"member_id": 2, "chore_id": 20},
        {"member_id": 3, "chore_id": 10},
    ]


def test_rotation_returns_empty_for_missing_members_or_chores():
    assert calculate_assignments([], [10, 20], 0) == []
    assert calculate_assignments([1, 2], [], 0) == []
