from flask import Blueprint, jsonify, request
from ..database import get_db
from ..services.rotation import calculate_assignments

api = Blueprint("api", __name__)

MAX_NAME_LENGTH = 60

def _get_household(household_id):
    db = get_db()
    return db.execute(
        "SELECT * FROM households WHERE id = ?", (household_id,)
    ).fetchone()

def _create_assignments(db, household_id, week_number, member_ids, chore_ids):
    pairs = calculate_assignments(member_ids, chore_ids, week_number)
    for pair in pairs:
        db.execute(
            """INSERT OR IGNORE INTO assignments
               (household_id, member_id, chore_id, week_number, completed)
               VALUES (?, ?, ?, ?, 0)""",
            (household_id, pair["member_id"], pair["chore_id"], week_number)
        )

def get_household_payload(household_id):
    db = get_db()
    household = _get_household(household_id)
    if household is None:
        return None

    members = db.execute(
        "SELECT id, name FROM members WHERE household_id = ? ORDER BY id",
        (household_id,)
    ).fetchall()

    chores = db.execute(
        "SELECT id, name FROM chores WHERE household_id = ? ORDER BY id",
        (household_id,)
    ).fetchall()

    assignments = db.execute(
        """SELECT a.id, a.week_number, a.completed,
                  m.name AS member, c.name AS chore
           FROM assignments a
           JOIN members m ON m.id = a.member_id
           JOIN chores c ON c.id = a.chore_id
           WHERE a.household_id = ? AND a.week_number = ?
           ORDER BY a.id""",
        (household_id, household["current_week"])
    ).fetchall()

    return {
        "id": household["id"],
        "name": household["name"],
        "current_week": household["current_week"],
        "members": [dict(x) for x in members],
        "chores": [dict(x) for x in chores],
        "assignments": [dict(x) for x in assignments],
    }

@api.post("/households")
def create_household():
    data = request.get_json(silent=True) or {}
    name = str(data.get("name", "")).strip()
    members = data.get("members")
    chores = data.get("chores")

    if not name:
        return jsonify({"error": "Household name is required."}), 400
    if not isinstance(members, list) or len(members) < 2:
        return jsonify({"error": "At least two members are required."}), 400
    if not isinstance(chores, list) or len(chores) < 2:
        return jsonify({"error": "At least two chores are required."}), 400

    clean_members = [str(x).strip() for x in members if str(x).strip()]
    clean_chores = [str(x).strip() for x in chores if str(x).strip()]

    if len(clean_members) < 2 or len(clean_chores) < 2:
        return jsonify({"error": "At least two non-empty members and chores are required."}), 400

    if any(len(x) > MAX_NAME_LENGTH for x in [name, *clean_members, *clean_chores]):
        return jsonify({"error": f"Names must be {MAX_NAME_LENGTH} characters or fewer."}), 400

    if len(set(x.lower() for x in clean_members)) != len(clean_members):
        return jsonify({"error": "Member names must be unique."}), 400
    if len(set(x.lower() for x in clean_chores)) != len(clean_chores):
        return jsonify({"error": "Chore names must be unique."}), 400

    db = get_db()
    cursor = db.execute(
        "INSERT INTO households (name, current_week) VALUES (?, 0)", (name,)
    )
    household_id = cursor.lastrowid

    member_ids = []
    for member in clean_members:
        cur = db.execute(
            "INSERT INTO members (household_id, name) VALUES (?, ?)",
            (household_id, member)
        )
        member_ids.append(cur.lastrowid)

    chore_ids = []
    for chore in clean_chores:
        cur = db.execute(
            "INSERT INTO chores (household_id, name) VALUES (?, ?)",
            (household_id, chore)
        )
        chore_ids.append(cur.lastrowid)

    _create_assignments(db, household_id, 0, member_ids, chore_ids)
    db.commit()

    return jsonify(get_household_payload(household_id)), 201

@api.get("/households/<int:household_id>")
def get_household(household_id):
    payload = get_household_payload(household_id)
    if payload is None:
        return jsonify({"error": "Household not found."}), 404
    return jsonify(payload)

@api.get("/households/<int:household_id>/assignments")
def get_assignments(household_id):
    payload = get_household_payload(household_id)
    if payload is None:
        return jsonify({"error": "Household not found."}), 404
    return jsonify({
        "household_id": household_id,
        "week": payload["current_week"],
        "assignments": payload["assignments"]
    })

@api.post("/households/<int:household_id>/rotate")
def rotate_household(household_id):
    db = get_db()
    household = _get_household(household_id)
    if household is None:
        return jsonify({"error": "Household not found."}), 404

    next_week = household["current_week"] + 1

    members = db.execute(
        "SELECT id FROM members WHERE household_id = ? ORDER BY id",
        (household_id,)
    ).fetchall()
    chores = db.execute(
        "SELECT id FROM chores WHERE household_id = ? ORDER BY id",
        (household_id,)
    ).fetchall()

    member_ids = [row["id"] for row in members]
    chore_ids = [row["id"] for row in chores]

    _create_assignments(db, household_id, next_week, member_ids, chore_ids)
    db.execute(
        "UPDATE households SET current_week = ? WHERE id = ?",
        (next_week, household_id)
    )
    db.commit()

    return jsonify(get_household_payload(household_id))

@api.post("/assignments/<int:assignment_id>/complete")
def complete_assignment(assignment_id):
    db = get_db()
    assignment = db.execute(
        "SELECT * FROM assignments WHERE id = ?", (assignment_id,)
    ).fetchone()

    if assignment is None:
        return jsonify({"error": "Assignment not found."}), 404

    db.execute(
        "UPDATE assignments SET completed = 1 WHERE id = ?",
        (assignment_id,)
    )
    db.commit()

    return jsonify({"id": assignment_id, "completed": True})
