from copy import deepcopy

import pytest
from fastapi.testclient import TestClient

import src.app as app_module


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setattr(app_module, "activities", deepcopy(app_module.activities))
    return TestClient(app_module.app)


def test_get_activities_returns_activity_data(client):
    response = client.get("/activities")

    assert response.status_code == 200
    activities = response.json()
    assert "Chess Club" in activities
    assert "participants" in activities["Chess Club"]


def test_signup_adds_participant(client):
    response = client.post(
        "/activities/Soccer%20Team/signup",
        params={"email": "student@example.com"},
    )

    assert response.status_code == 200
    assert response.json() == {
        "message": "Signed up student@example.com for Soccer Team"
    }
    participants = client.get("/activities").json()["Soccer Team"]["participants"]
    assert "student@example.com" in participants


def test_signup_rejects_duplicate_participant(client):
    url = "/activities/Soccer%20Team/signup"
    params = {"email": "student@example.com"}
    assert client.post(url, params=params).status_code == 200

    response = client.post(url, params=params)

    assert response.status_code == 400
    assert response.json()["detail"] == "Student is already signed up for this activity"
    participants = client.get("/activities").json()["Soccer Team"]["participants"]
    assert participants.count("student@example.com") == 1


def test_signup_rejects_unknown_activity(client):
    response = client.post(
        "/activities/Unknown%20Club/signup",
        params={"email": "student@example.com"},
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"


def test_unregister_removes_participant(client):
    signup_url = "/activities/Soccer%20Team/signup"
    params = {"email": "student@example.com"}
    assert client.post(signup_url, params=params).status_code == 200

    response = client.delete(signup_url, params=params)

    assert response.status_code == 200
    assert response.json() == {
        "message": "Unregistered student@example.com from Soccer Team"
    }
    participants = client.get("/activities").json()["Soccer Team"]["participants"]
    assert "student@example.com" not in participants


def test_unregister_rejects_unregistered_participant(client):
    response = client.delete(
        "/activities/Soccer%20Team/signup",
        params={"email": "student@example.com"},
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Student is not signed up for this activity"


def test_unregister_rejects_unknown_activity(client):
    response = client.delete(
        "/activities/Unknown%20Club/signup",
        params={"email": "student@example.com"},
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"
