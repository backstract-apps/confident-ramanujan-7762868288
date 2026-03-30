

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-f54c8698c4844a0f93262a23607ba516-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3NzQ4NjM3MTksInAiOnsicm9hIjp7Im5zIjpbIjAxOWQzZTFmLTAxMDEtNzk3OS1iYmY0LWI3MmU5MTc5MmY5YSJdfSwicnciOnsibnMiOlsiMDE5ZDNlMWYtMDEwMS03OTc5LWJiZjQtYjcyZTkxNzkyZjlhIl19fSwicmlkIjoiMzVhNWVkMDAtNmY2Yy00YzIzLTg3ZTItMzU5ZWQzYjM4MGYzIn0.WBZvGnFqFTxpjEgj-NfKTLIpt2dtEe_ATJUI1vv4DkHzp3w5rwuPAyTP0wcgz3UGaqzcQphQg-iZ0PhlHZ5oBg",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()

