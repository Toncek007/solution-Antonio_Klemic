from fastapi import FastAPI, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from typing import Optional
import httpx

# Uvozimo konfiguraciju baze i model iz naših datoteka
from database import AsyncSessionLocal
from models import TicketDB

app = FastAPI()

# Pydantic model (služi za validaciju ulaznog JSON-a)
class Ticket(BaseModel):
    id: int
    title: str
    status: str
    priority: str
    assignee: str

class TicketUpdate(BaseModel):
    title: Optional[str] = None
    status: Optional[str] = None
    priority: Optional[str] = None
    assignee: Optional[str] = None

# Dependency funkcija: Otvara i zatvara vezu s bazom za svaki HTTP zahtjev
async def get_db():
    async with AsyncSessionLocal() as session:
        yield session

@app.get("/")
def provjera_statusa():
    return {"poruka": "TicketHub API uspješno pokrenut!"}

# Ažurirana POST ruta koja sada koristi asinkronu bazu
@app.post("/tickets")
async def create_ticket(ticket: Ticket, db: AsyncSession = Depends(get_db)):
    
    # 1. Mapiranje: Prebacujemo podatke iz Pydantica (zahtjev) u SQLAlchemy (baza)
    novi_ticket = TicketDB(
        id=ticket.id,
        title=ticket.title,
        status=ticket.status,
        priority=ticket.priority,
        assignee=ticket.assignee
    )
    
    # 2. Zapisivanje u bazu
    db.add(novi_ticket)            # Pripremamo objekt za unos
    await db.commit()              # Asinkrono zapisujemo promjene u bazu
    await db.refresh(novi_ticket)  # Osvježavamo objekt s podacima iz baze (npr. ako baza sama generira neke ID-ove)
    
    return {"poruka": "Ticket uspješno spremljen u bazu", "ticket": novi_ticket}

@app.get("/tickets")
async def get_tickets(
    status: Optional[str] = None,
    priority: Optional[str] = None,
    skip: int = 0,
    limit: int = 10,
    db: AsyncSession = Depends(get_db)
):
    # 1. Gradimo osnovni upit
    upit = select(TicketDB)
    
    # 2. Dodajemo filtere samo ako ih je korisnik proslijedio
    if status:
        upit = upit.where(TicketDB.status == status)
    if priority:
        upit = upit.where(TicketDB.priority == priority)
        
    # 3. Dodajemo paginaciju (offset preskače određeni broj, a limit ograničava broj vraćenih rezultata)
    upit = upit.offset(skip).limit(limit)
    
    # 4. Izvršavamo upit i izvlačimo podatke
    rezultat = await db.execute(upit)
    ticketi = rezultat.scalars().all()
    
    # 5. Skraćivanje teksta (opisa) na maksimalno 100 znakova prema zahtjevu zadatka
    for t in ticketi:
        if t.title and len(t.title) > 100:
            t.title = t.title[:97] + "..."
            
    return ticketi

@app.get("/tickets/search")
async def search_tickets(q: str, db: AsyncSession = Depends(get_db)):
    # WHERE uvjet koji provjerava sadrži li naslov (title) traženi pojam (q)
    upit = select(TicketDB).where(TicketDB.title.contains(q))
    rezultat = await db.execute(upit)
    
    ticketi = rezultat.scalars().all()
    
    # Ako pretraga ne nađe ništa, možemo vratiti praznu listu
    return ticketi

@app.post("/sync")
async def sync_dummyjson(db: AsyncSession = Depends(get_db)):
    # Otvaramo asinkronog klijenta za HTTP pozive
    async with httpx.AsyncClient() as client:
        
        # 1. Dohvaćanje korisnika (da dobijemo usernames)
        users_response = await client.get("https://dummyjson.com/users?limit=0")
        users_data = users_response.json().get("users", [])
        # Radimo rječnik radi bržeg mapiranja: {id: "username"}
        user_map = {user["id"]: user["username"] for user in users_data}
        
        # 2. Dohvaćanje taskova (todos)
        todos_response = await client.get("https://dummyjson.com/todos?limit=0")
        todos_data = todos_response.json().get("todos", [])
        
        # 3. Transformacija i spremanje u bazu
        for todo in todos_data:
            # Status logiku traži zadatak: "closed" ako je completed == true, inače "open"
            status = "closed" if todo["completed"] else "open"
            
            # Priority: id % 3 -> low/medium/high
            ostatak = todo["id"] % 3
            if ostatak == 0:
                priority = "high"
            elif ostatak == 1:
                priority = "low"
            else:
                priority = "medium"
                
            # Dohvaćanje korisničkog imena iz onog rječnika
            assignee = user_map.get(todo["userId"], "nepoznato")
            
            novi_ticket = TicketDB(
                id=todo["id"],
                title=todo["todo"],
                status=status,
                priority=priority,
                assignee=assignee
            )
            
            # Koristimo merge umjesto add. Merge provjerava postoji li već zapis s tim ID-jem.
            # Ako postoji, ažurirat će ga, ako ne, stvorit će novi. Ovo sprječava greške kod ponovnog pokretanja.
            await db.merge(novi_ticket)
            
        await db.commit()
        
    return {"poruka": "Podaci su uspješno preuzeti s DummyJSON-a i spremljeni u bazu."}

@app.get("/tickets/{id}")
async def get_ticket_details(id: int, db: AsyncSession = Depends(get_db)):
    # 1. Tražimo ticket u našoj lokalnoj bazi
    upit = select(TicketDB).where(TicketDB.id == id)
    rezultat = await db.execute(upit)
    ticket = rezultat.scalars().first()  # Koristimo .first() jer očekujemo samo jedan rezultat
    
    # Ako ticket ne postoji, vraćamo 404 grešku
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket nije pronađen")
        
    # 2. Asinkrono dohvaćamo originalni JSON s DummyJSON-a
    async with httpx.AsyncClient() as client:
        odgovor = await client.get(f"https://dummyjson.com/todos/{id}")
        
        # Provjeravamo je li vanjski API uspješno vratio podatke
        if odgovor.status_code == 200:
            originalni_json = odgovor.json()
        else:
            originalni_json = {"poruka": "Nije moguće dohvatiti podatke s vanjskog izvora"}
            
    # 3. Vraćamo kombinirani rezultat
    return {
        "lokalni_ticket": ticket,
        "izvorni_json": originalni_json
    }

@app.patch("/tickets/{id}")
async def update_ticket(id: int, ticket_update: TicketUpdate, db: AsyncSession = Depends(get_db)):
    # 1. Prvo tražimo postoji li uopće taj ticket u bazi
    upit = select(TicketDB).where(TicketDB.id == id)
    rezultat = await db.execute(upit)
    ticket = rezultat.scalars().first()
    
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket nije pronađen")
        
    # 2. Pydantic magija: izvlačimo samo ona polja koja je korisnik zapravo poslao
    # exclude_unset=True je ključno jer ignorira polja koja su ostala "None"
    update_data = ticket_update.model_dump(exclude_unset=True)
    
    # 3. Ažuriramo atribute na našem SQLAlchemy objektu
    for kljuc, vrijednost in update_data.items():
        setattr(ticket, kljuc, vrijednost)
        
    # 4. Asinkrono spremamo promjene koje će preživjeti restart servisa
    await db.commit()
    await db.refresh(ticket)
    
    return {"poruka": "Ticket uspješno ažuriran", "ticket": ticket}