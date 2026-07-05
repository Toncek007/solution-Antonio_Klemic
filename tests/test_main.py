from fastapi.testclient import TestClient
import sys
import os

# Dodajemo glavni direktorij u Python path kako bi testovi mogli pronaći main.py
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from main import app

# Inicijalizacija FastAPI test klijenta (ponaša se kao Swagger/preglednik)
client = TestClient(app)

def test_provjera_statusa():
    # Simuliramo slanje GET zahtjeva na osnovnu rutu
    response = client.get("/")
    
    # 1. Tvrdnja: Očekujemo da server vrati HTTP status 200 (OK)
    assert response.status_code == 200
    
    # 2. Tvrdnja: Očekujemo da se JSON odgovor točno poklapa s onim u kodu
    assert response.json() == {"poruka": "TicketHub API uspješno pokrenut!"}