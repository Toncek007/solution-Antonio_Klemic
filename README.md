# Abysalto TicketHub API

Ovaj repozitorij sadrži rješenje stručnog zadatka za Abysalto Akademiju. Projekt predstavlja middleware REST servis koji prikuplja, pohranjuje i izlaže "support tickete" iz vanjskog izvora podataka.

## 🛠️ Tehnološki Stack

* **Python 3.11** (async/await)
* **FastAPI** (Web framework, automatski OpenAPI opis)
* **Pydantic** (Validacija i serijalizacija podataka)
* **SQLAlchemy 2.x & aiosqlite** (Asinkroni pristup SQLite bazi)
* **Alembic** (Migracije sheme baze)
* **httpx** (Asinkroni pozivi prema vanjskom DummyJSON API-ju)
* **pytest** (Jedinični testovi)
* **Docker & Docker Compose** (Kontejnerizacija)

---

## 🚀 Postavljanje okruženja i pokretanje

Projekt je u potpunosti kontejneriziran kako bi se osiguralo izolirano i stabilno okruženje.

### Opcija 1: Pokretanje putem Docker Composea (Preporučeno)

Ovo je najbrži način za pokretanje aplikacije bez potrebe za lokalnim instalacijama paketa.

1. Klonirajte ovaj repozitorij.
2. Otvorite terminal u glavnom direktoriju projekta (gdje se nalazi `docker-compose.yml`).
3. Pokrenite naredbu za izgradnju i pokretanje kontejnera:
   ```bash
   docker-compose up --build

Aplikacija je sada dostupna. API dokumentaciju (Swagger UI) možete otvoriti na:
http://127.0.0.1:8000/docs

### Opcija 2: Lokalno pokretanje (Virtualno okruženje)

Ako preferirate pokretanje aplikacije izravno na vašem operativnom sustavu:

1. Kreirajte virtualno okruženje:
python -m venv venv

2. Aktivirajte okruženje:
Windows: venv\Scripts\activate
Linux/Mac: source venv/bin/activate

3. Instalirajte potrebne ovisnosti iz requirements.txt datoteke:
pip install -r requirements.txt

4. Izvršite Alembic migracije kako bi se kreirala lokalna tickethub.db baza podataka:
alembic upgrade head

5. Pokrenite Uvicorn server:
uvicorn main:app --reload

### Pokretanje testova
U projektu je implementiran osnovni integracijski test koristeći pytest. Za pokretanje testova, uvjerite se da ste unutar virtualnog okruženja (ili unutar kontejnera) i u glavnom direktoriju pokrenite:
pytest

### Korištenje AI alata
Sukladno napomenama iz zadatka, tijekom razvoja ovog rješenja korišten je AI asistent (Gemini). AI nije korišten za slijepo generiranje cijele aplikacije, već kao interaktivni tehnički mentor za specifične arhitektonske izazove.

Glavne točke gdje je AI pružio asistenciju:
- Postavljanje asinkronog SQLAlchemy engine-a i mapiranje Pydantic modela u SQLAlchemy modele.

- Pomoć pri debagiranju i pravilnoj konfiguraciji migrations/env.py datoteke kako bi Alembic uspješno prepoznao metapodatke za autogeneriranje migracija.

- Savjeti oko pravilne strukture Dockerfile i docker-compose.yml datoteka za Python 3.11 okruženje.