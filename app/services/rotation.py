def calculate_assignments(member_ids, chore_ids, week_number):
    # Deterministic cyclic rotation.
    # Week 0: A-X, B-Y, C-Z
    # Week 1: A-Y, B-Z, C-X
    # Week 2: A-Z, B-X, C-Y
    if not member_ids or not chore_ids:
        return []

    return [
        {
            "member_id": member_id,
            "chore_id": chore_ids[(index + week_number) % len(chore_ids)]
        }
        for index, member_id in enumerate(member_ids)
    ]
