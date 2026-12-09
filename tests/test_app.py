import copy

import pytest
from fastapi.testclient import TestClient

from src.app import activities, app


@pytest.fixture
def client():
    original_activities = copy.deepcopy(activities)
    with TestClient(app) as test_client:
        yield test_client
    activities.clear()
    activities.update(original_activities)


def test_signup_prevents_duplicate_registration(client):
    activity_name = "Chess Club"
    email = "newstudent@mergington.edu"

    first_response = client.post(
        f"/activities/{activity_name}/signup", params={"email": email}
    )
    duplicate_response = client.post(
        f"/activities/{activity_name}/signup", params={"email": email}
    )

    assert first_response.status_code == 200
    assert duplicate_response.status_code == 400
    assert activities[activity_name]["participants"].count(email) == 1


def test_signup_returns_not_found_for_unknown_activity(client):
    response = client.post(
        "/activities/Unknown/signup", params={"email": "student@mergington.edu"}
    )

    assert response.status_code == 404


def test_unregister_removes_registered_student(client):
    activity_name = "Chess Club"
    email = activities[activity_name]["participants"][0]

    response = client.delete(
        f"/activities/{activity_name}/signup", params={"email": email}
    )

    assert response.status_code == 200
    assert email not in activities[activity_name]["participants"]


def test_unregister_returns_not_found_for_unregistered_student(client):
    response = client.delete(
        "/activities/Chess Club/signup",
        params={"email": "unregistered@mergington.edu"},
    )

    assert response.status_code == 404


def test_activities_include_additional_samples(client):
    response = client.get("/activities")

    assert response.status_code == 200
    assert len(response.json()) >= 9
