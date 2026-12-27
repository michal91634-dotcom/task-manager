from app.security import create_token, read_token


def test_token_contains_user_details():
    token = create_token("ruti", "developer")
    content = read_token(token)
    assert content["sub"] == "ruti"
    assert content["role"] == "developer"

def test_request_without_token_is_blocked(client):
    response = client.get("/tasks")
    assert response.status_code == 401