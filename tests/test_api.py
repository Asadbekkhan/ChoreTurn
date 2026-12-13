def payload():
    return {
        "name": "Test Apartment",
        "members": ["Asad", "Aziz", "John"],
        "chores": ["Kitchen", "Bathroom", "Trash"]
    }

def test_create_household(client):
    response = client.post("/api/households", json=payload())
    assert response.status_code == 201
    data = response.get_json()
    assert data["name"] == "Test Apartment"
    assert len(data["members"]) == 3
    assert len(data["chores"]) == 3
    assert len(data["assignments"]) == 3

def test_get_assignments(client):
    created = client.post("/api/households", json=payload())
    hid = created.get_json()["id"]
    response = client.get(f"/api/households/{hid}/assignments")
    assert response.status_code == 200
    assert len(response.get_json()["assignments"]) == 3

def test_rotate_household(client):
    created = client.post("/api/households", json=payload())
    hid = created.get_json()["id"]
    before = client.get(f"/api/households/{hid}/assignments").get_json()["assignments"]
    response = client.post(f"/api/households/{hid}/rotate")
    assert response.status_code == 200
    after = response.get_json()["assignments"]
    assert response.get_json()["current_week"] == 1
    assert before[0]["chore"] != after[0]["chore"]

def test_complete_assignment(client):
    created = client.post("/api/households", json=payload())
    aid = created.get_json()["assignments"][0]["id"]
    response = client.post(f"/api/assignments/{aid}/complete")
    assert response.status_code == 200
    assert response.get_json()["completed"] is True

def test_invalid_household_rejected(client):
    response = client.post("/api/households", json={
        "name": "Invalid", "members": [], "chores": []
    })
    assert response.status_code == 400
    assert "required" in response.get_json()["error"].lower()


def test_duplicate_member_names_rejected_case_insensitively(client):
    response = client.post("/api/households", json={
        "name": "Duplicate Test",
        "members": ["Alex", " alex "],
        "chores": ["Kitchen", "Bathroom"],
    })
    assert response.status_code == 400
    assert "unique" in response.get_json()["error"].lower()


def test_unknown_household_returns_404(client):
    response = client.get("/api/households/9999")
    assert response.status_code == 404


def test_unknown_assignment_returns_404(client):
    response = client.post("/api/assignments/9999/complete")
    assert response.status_code == 404


def test_household_payloads_are_scoped_to_requested_household(client):
    first = client.post("/api/households", json={
        "name": "First Apartment",
        "members": ["Alex", "Sam"],
        "chores": ["Kitchen", "Trash"],
    }).get_json()
    second = client.post("/api/households", json={
        "name": "Second Apartment",
        "members": ["Taylor", "Morgan"],
        "chores": ["Bathroom", "Floors"],
    }).get_json()

    first_response = client.get(f"/api/households/{first['id']}").get_json()
    second_response = client.get(f"/api/households/{second['id']}").get_json()

    assert first_response["name"] == "First Apartment"
    assert {m["name"] for m in first_response["members"]} == {"Alex", "Sam"}
    assert second_response["name"] == "Second Apartment"
    assert {m["name"] for m in second_response["members"]} == {"Taylor", "Morgan"}
    assert "Taylor" not in {m["name"] for m in first_response["members"]}



def test_overlong_names_rejected(client):
    data = payload()
    data["members"] = ["A" * 61, "Aziz"]
    response = client.post("/api/households", json=data)
    assert response.status_code == 400
    assert "60 characters" in response.get_json()["error"]


def test_name_at_length_limit_accepted(client):
    data = payload()
    data["name"] = "H" * 60
    response = client.post("/api/households", json=data)
    assert response.status_code == 201


def test_household_can_be_reloaded_after_rotation(client):
    hid = client.post("/api/households", json=payload()).get_json()["id"]
    client.post(f"/api/households/{hid}/rotate")
    reloaded = client.get(f"/api/households/{hid}").get_json()
    assert reloaded["current_week"] == 1
    assert len(reloaded["assignments"]) == 3
