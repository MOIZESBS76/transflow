import os
import asyncio
from faststream.rabbit import RabbitBroker
from faststream import FastStream
from src.database.mongo_client import get_corridas_db, close_mongo
from src.database.redis_client import incrementar_saldo_motorista, close_redis
from datetime import datetime

RABBITMQ_HOST = os.getenv("RABBITMQ_HOST", "localhost")
RABBITMQ_PORT = int(os.getenv("RABBITMQ_PORT", 5672))
RABBITMQ_USER = os.getenv("RABBITMQ_USER", "guest")
RABBITMQ_PASSWORD = os.getenv("RABBITMQ_PASSWORD", "guest")

# Conectar ao RabbitMQ
broker = RabbitBroker(
    url=f"amqp://{RABBITMQ_USER}:{RABBITMQ_PASSWORD}@{RABBITMQ_HOST}:{RABBITMQ_PORT}/"
)

app = FastStream(broker)

@app.on_startup
async def on_startup():
    print("\n" + "="*60)
    print("🚀 Consumer iniciado e aguardando eventos...")
    print("="*60 + "\n")

@app.on_shutdown
async def on_shutdown():
    print("\n👋 Consumer encerrando...")
    close_mongo()
    close_redis()

@broker.subscriber("corrida_finalizada")
async def processar_corrida_finalizada(message: dict):
    """
    Consome evento de corrida finalizada e atualiza Redis + MongoDB
    """
    try:
        print(f"\n{'='*60}")
        print(f"📨 EVENTO RECEBIDO DO RABBITMQ")
        print(f"{'='*60}")
        
        # Extrair dados da mensagem
        id_corrida = message.get("id_corrida")
        motorista = message.get("motorista")
        valor = message.get("valor")
        forma_pagamento = message.get("forma_pagamento")
        
        print(f"ID Corrida: {id_corrida}")
        print(f"Motorista: {motorista}")
        print(f"Valor: R$ {valor}")
        print(f"Pagamento: {forma_pagamento}")
        
        # 1. Atualizar saldo do motorista no Redis
        print(f"\n💾 Atualizando saldo no Redis...")
        novo_saldo = incrementar_saldo_motorista(motorista, valor)
        
        if novo_saldo is None:
            raise Exception(f"Erro ao atualizar saldo de {motorista}")
        
        print(f"✅ Saldo de {motorista} atualizado: R$ {novo_saldo}")
        
        # 2. Atualizar status da corrida no MongoDB
        print(f"\n📝 Atualizando corrida no MongoDB...")
        corridas_collection = get_corridas_db()
        resultado = corridas_collection.update_one(
            {"id_corrida": id_corrida},
            {
                "$set": {
                    "status": "processada",
                    "data_processamento": datetime.utcnow().isoformat(),
                    "saldo_motorista_atualizado": novo_saldo
                }
            }
        )
        
        if resultado.modified_count > 0:
            print(f"✅ Corrida {id_corrida} processada com sucesso!")
            print(f"   Novo saldo: R$ {novo_saldo}")
            print(f"{'='*60}\n")
        else:
            print(f"⚠️ Corrida {id_corrida} não encontrada no MongoDB")
            
    except Exception as e:
        print(f"❌ Erro ao processar evento: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(app.run())