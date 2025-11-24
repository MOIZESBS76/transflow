import os
from pymongo import MongoClient
from contextlib import contextmanager

MONGO_HOST = os.getenv("MONGO_HOST", "localhost")
MONGO_PORT = int(os.getenv("MONGO_PORT", 27017))
MONGO_DB = os.getenv("MONGO_DB", "transflow")
MONGO_USER = os.getenv("MONGO_USER", "admin")
MONGO_PASSWORD = os.getenv("MONGO_PASSWORD", "admin123")

# Construir URI de conexão
MONGO_URI = f"mongodb://{MONGO_USER}:{MONGO_PASSWORD}@{MONGO_HOST}:{MONGO_PORT}"

# Criar cliente
mongo_client = MongoClient(MONGO_URI)
db = mongo_client[MONGO_DB]

# Coleção de corridas
corridas_collection = db["corridas"]

# Criar índices
try:
    corridas_collection.create_index("id_corrida", unique=True)
    corridas_collection.create_index("forma_pagamento")
    corridas_collection.create_index("motorista.nome")
except Exception as e:
    print(f"Erro ao criar índices: {e}")

def get_corridas_db():
    """Retorna a coleção de corridas"""
    return corridas_collection

def close_mongo():
    """Fecha a conexão com MongoDB"""
    mongo_client.close()