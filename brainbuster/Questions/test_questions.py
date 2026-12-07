from api import app

def test_random_questions():
    client = app.test_client()
    response = client.get("/random")

    assert response.status_code == 200
    assert len(response.json) == 15
