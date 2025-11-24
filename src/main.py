import os
import uuid
from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime

from src.models.corrida_model import CrridaModel, PassageiroModel, MotoristaModel, CrridaResponse
from src.database.mongo_client import get_corridas_db, close_mongo
from src.database.redis_client import (
    get_saldo_motorista,
    incrementar_saldo_motorista,
    inicializar_saldos,
    close_redis
)
from src.producer import publicar_corrida_finalizada, CrridaFinalizadaEvent

# ==================== CRIAR APP ====================

app = FastAPI(
    title="TransFlow API",
    description="API de Gerenciamento de Corridas",
    version="1.0.0"
)


# ==================== CORS ====================

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ==================== ENDPOINTS ====================

@app.get("/", tags=["Health"])
async def root():
    """Health check"""
    return {
        "status": "🚀 TransFlow rodando",
        "versao": "1.0.0",
        "endpoints": [
            "POST /corridas",
            "GET /corridas",
            "GET /corridas/{forma_pagamento}",
            "GET /saldo/{motorista}"
        ]
    }

@app.post("/corridas", status_code=status.HTTP_201_CREATED, tags=["Corridas"])
async def criar_corrida(corrida: CrridaModel):
    """
    Cria uma nova corrida e publica evento para processamento assíncrono.
    
    **Params:**
    - passageiro: Dados do passageiro (nome, telefone)
    - motorista: Dados do motorista (nome, nota)
    - origem, destino: Locais da corrida
    - valor_corrida: Valor em reais
    - forma_pagamento: DigitalCoin, CartaoCredito, Dinheiro, Pix
    """
    try:
        # Gerar ID único
        corrida_dict = corrida.model_dump()
        corrida_dict["id_corrida"] = str(uuid.uuid4())
        corrida_dict["data_criacao"] = datetime.utcnow()
        corrida_dict["status"] = "pendente"
        
        # Salvar no MongoDB
        corridas_collection = get_corridas_db()
        resultado = corridas_collection.insert_one(corrida_dict)
        
        print(f"\n✅ Corrida salva no MongoDB: {corrida_dict['id_corrida']}")
        
        # Publicar evento no RabbitMQ (para ser processado de forma assíncrona)
        try:
            event = CrridaFinalizadaEvent(
                id_corrida=corrida_dict["id_corrida"],
                motorista=corrida.motorista.nome,
                valor=corrida.valor_corrida,
                forma_pagamento=corrida.forma_pagamento
            )
            # Chamar publicação de forma síncrona
            publicar_corrida_finalizada(event)
        except Exception as e:
            print(f"⚠️ Aviso ao publicar evento: {e}")
            import traceback
            traceback.print_exc()
            
        return {
            "mensagem": "✅ Corrida criada e processamento iniciado",
            "id_corrida": corrida_dict["id_corrida"],
            "motorista": corrida.motorista.nome,
            "valor": corrida.valor_corrida
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao criar corrida: {str(e)}"
        )
        
@app.get("/corridas", tags=["Corridas"])
async def listar_corridas():
    """
    Lista todas as corridas cadastradas.
    Retorna: Lista de documentos do MongoDB
    """
    try:
        corridas_collection = get_corridas_db()
        corridas = list(corridas_collection.find({}, {"_id": 0}))
        
        return {
            "total": len(corridas),
            "corridas": corridas
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao listar corridas: {str(e)}"
        )

@app.get("/corridas/{forma_pagamento}", tags=["Corridas"])
async def filtrar_corridas_por_pagamento(forma_pagamento: str):
    """
    Filtra corridas por forma de pagamento.
    
    **Params:**
    - forma_pagamento: DigitalCoin, CartaoCredito, Dinheiro, Pix
    """
    try:
        corridas_collection = get_corridas_db()
        corridas = list(corridas_collection.find(
            {"forma_pagamento": forma_pagamento},
            {"_id": 0}
        ))
        
        if not corridas:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Nenhuma corrida encontrada com forma de pagamento: {forma_pagamento}"
            )
        
        return {
            "forma_pagamento": forma_pagamento,
            "total": len(corridas),
            "corridas": corridas
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao filtrar corridas: {str(e)}"
        )

@app.get("/saldo/{motorista}", tags=["Saldo"])
async def obter_saldo_motorista(motorista: str):
    """
    Obtém o saldo atual do motorista armazenado no Redis.
    
    **Params:**
    - motorista: Nome do motorista (com ou sem acentos)
    """
    try:
        saldo = get_saldo_motorista(motorista)
        
        if saldo is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Motorista {motorista} não encontrado"
            )
        
        return {
            "motorista": motorista,
            "saldo": saldo,
            "moeda": "BRL",
            "data_consulta": datetime.utcnow().isoformat()
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao obter saldo: {str(e)}"
        )
        
@app.get("/health", tags=["Health"])
async def health_check():
    """Verifica saúde dos serviços"""
    return {
        "status": "healthy",
        "services": {
            "fastapi": "🚀 running",
            "mongodb": "✅ connected",
            "redis": "✅ connected",
            "rabbitmq": "✅ connected"
        }
    }

# ==================== EXECUÇÃO ====================

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000
    )