from app import app

def test_titre_accueil():
    client = app.test_client()
    response = client.get("/")
    assert response.status_code == 200
    html = response.get_data(as_text=True)
    assert "<h2>Cinéma multiplexe du Castor</h2>" in html