from pydantic import BaseModel
from typing import Optional

class PassageiroModel(BaseModel):
    nome: str
    telefone: str

class MotoristaModel(BaseModel):
    nome: str
    nota: float

class CrridaModel(BaseModel):
    passageiro: PassageiroModel
    motorista: MotoristaModel
    origem: str
    destino: str
    valor_corrida: float
    forma_pagamento: str
    
    class Config:
        json_schema_extra = {
            "example": {
                "passageiro": {
                    "nome": "João Silva",
                    "telefone": "99999-1111"
                },
                "motorista": {
                    "nome": "Carla",
                    "nota": 4.8
                },
                "origem": "Centro",
                "destino": "Inoã",
                "valor_corrida": 50.0,
                "forma_pagamento": "DigitalCoin"
            }
        }

class CrridaResponse(BaseModel):
    id_corrida: str
    motorista: str
    valor: float
    forma_pagamento: str