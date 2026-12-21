def register_user(client, name, email):
    return client.post(
        "/auth/register",
        json={
            "full_name": name,
            "email": email,
            "password": "StrongPass123"
        }
    )


def login_user(client, email, password="StrongPass123"):
    return client.post(
        "/auth/login",
        json={"email": email, "password": password}
    )


def job_payload(company="Google", title="Software Engineer"):
    return {
        "company_name": company,
        "job_title": title,
        "job_type": "Full-time",
        "location": "Bangalore",
        "salary": "12 LPA",
        "status": "Wishlist",
        "notes": "Integration test"
    }


def test_health_endpoint(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_user_registration_api(client):
    response = register_user(client, "Test User", "test@example.com")

    assert response.status_code == 201
    assert response.json()["email"] == "test@example.com"
    assert "hashed_password" not in response.json()


def test_duplicate_registration_is_rejected(client):
    register_user(client, "Test User", "test@example.com")

    response = register_user(client, "Another User", "test@example.com")

    assert response.status_code == 409
    assert response.json()["detail"] == "Email already registered"


def test_registration_rejects_invalid_email(client):
    response = client.post(
        "/auth/register",
        json={
            "full_name": "Test User",
            "email": "not-an-email",
            "password": "StrongPass123"
        }
    )

    assert response.status_code == 422


def test_login_returns_bearer_token(client, registered_user):
    response = login_user(client, "test.user@example.com")

    assert response.status_code == 200
    assert response.json()["token_type"] == "bearer"
    assert response.json()["access_token"]


def test_login_rejects_wrong_password(client, registered_user):
    response = login_user(client, "test.user@example.com", "WrongPass123")

    assert response.status_code == 401


def test_profile_requires_authentication(client):
    response = client.get("/users/me")

    assert response.status_code == 401
    assert response.json()["detail"] == "Authentication required"


def test_get_current_profile(authenticated_client, registered_user):
    response = authenticated_client.get("/users/me")

    assert response.status_code == 200
    assert response.json()["id"] == registered_user["id"]
    assert response.json()["full_name"] == "Test User"


def test_update_current_profile(authenticated_client):
    response = authenticated_client.patch(
        "/users/me",
        json={"full_name": "Updated User"}
    )

    assert response.status_code == 200
    assert response.json()["full_name"] == "Updated User"


def test_empty_profile_update_is_rejected(authenticated_client):
    response = authenticated_client.patch("/users/me", json={})

    assert response.status_code == 400


def test_create_job_application(authenticated_client, registered_user):
    response = authenticated_client.post(
        "/job-applications/",
        json=job_payload()
    )

    assert response.status_code == 201
    assert response.json()["company_name"] == "Google"
    assert response.json()["user_id"] == registered_user["id"]


def test_list_job_applications(authenticated_client):
    authenticated_client.post("/job-applications/", json=job_payload())

    response = authenticated_client.get("/job-applications/")

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["company_name"] == "Google"


def test_get_single_job_application(authenticated_client):
    created = authenticated_client.post(
        "/job-applications/",
        json=job_payload()
    ).json()

    response = authenticated_client.get(
        f"/job-applications/{created['id']}"
    )

    assert response.status_code == 200
    assert response.json()["id"] == created["id"]


def test_update_job_application(authenticated_client):
    created = authenticated_client.post(
        "/job-applications/",
        json=job_payload()
    ).json()

    response = authenticated_client.patch(
        f"/job-applications/{created['id']}",
        json={"status": "Interview"}
    )

    assert response.status_code == 200
    assert response.json()["status"] == "Interview"


def test_invalid_job_status_is_rejected(authenticated_client):
    response = authenticated_client.post(
        "/job-applications/",
        json={**job_payload(), "status": "Unknown"}
    )

    assert response.status_code == 422


def test_empty_job_update_is_rejected(authenticated_client):
    created = authenticated_client.post(
        "/job-applications/",
        json=job_payload()
    ).json()

    response = authenticated_client.patch(
        f"/job-applications/{created['id']}",
        json={}
    )

    assert response.status_code == 400


def test_user_cannot_access_another_users_job_application(
    client,
    authenticated_client
):
    created = authenticated_client.post(
        "/job-applications/",
        json=job_payload()
    ).json()

    register_user(client, "Second User", "second@example.com")
    second_login = login_user(client, "second@example.com")
    second_token = second_login.json()["access_token"]

    response = client.get(
        f"/job-applications/{created['id']}",
        headers={"Authorization": f"Bearer {second_token}"}
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Job application not found"


def test_user_cannot_update_another_users_job_application(
    client,
    authenticated_client
):
    created = authenticated_client.post(
        "/job-applications/",
        json=job_payload()
    ).json()

    register_user(client, "Second User", "second@example.com")
    second_token = login_user(client, "second@example.com").json()["access_token"]

    response = client.patch(
        f"/job-applications/{created['id']}",
        json={"status": "Offer"},
        headers={"Authorization": f"Bearer {second_token}"}
    )

    assert response.status_code == 404
