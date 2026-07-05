from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from sqlalchemy.orm import declarative_base

# 1. Definiramo putanju do baze (kreirat će se datoteka tickethub.db u mapi)
DATABASE_URL = "sqlite+aiosqlite:///./tickethub.db"

# 2. Engine je "motor" koji asinkrono šalje upite u bazu
engine = create_async_engine(DATABASE_URL, echo=True)

# 3. SessionLocal će nam služiti za otvaranje i zatvaranje konekcija (transakcija)
AsyncSessionLocal = async_sessionmaker(engine, autoflush=False, autocommit=False, expire_on_commit=False)

# 4. Base je temeljna klasa iz koje će svi naši modeli baze nasljeđivati
Base = declarative_base()