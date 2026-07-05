# Koristimo službenu Python 3.11 sliku prema specifikaciji iz zadatka [cite: 18]
FROM python:3.11-slim

# Onemogućujemo kreiranje .pyc datoteka i osiguravamo ispis logova u terminal
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Postavljamo radni direktorij unutar kontejnera
WORKDIR /app

# Kopiramo requirements.txt datoteku u kontejner
COPY requirements.txt .

# Instaliramo potrebne Python pakete
RUN pip install --no-cache-dir -r requirements.txt

# Kopiramo sav ostali kod iz našeg lokalnog foldera u kontejner
COPY . .

# Izlažemo port na kojem će se vrtjeti aplikacija
EXPOSE 8000

# Naredba koja se automatski izvršava pri pokretanju kontejnera
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]