import os
import json
import pika
from pydantic import BaseModel

class CrridaFinalizadaEvent(BaseModel):
    id_corrida: str
    motorista: str
    valor: float
    forma_pagamento: str

RABBITMQ_HOST = os.getenv("RABBITMQ_HOST", "localhost")
RABBITMQ_PORT = int(os.getenv("RABBITMQ_PORT", 5672))
RABBITMQ_USER = os.getenv("RABBITMQ_USER", "guest")
RABBITMQ_PASSWORD = os.getenv("RABBITMQ_PASSWORD", "guest")

def publicar_corrida_finalizada(event: CrridaFinalizadaEvent):
    """
    Publica evento de corrida finalizada no RabbitMQ usando pika
    """
    try:
        print(f"\n{'='*60}")
        print(f"?? PUBLICANDO EVENTO NO RABBITMQ")
        print(f"{'='*60}")
        print(f"ID Corrida: {event.id_corrida}")
        print(f"Motorista: {event.motorista}")
        print(f"Valor: R$ {event.valor}")
        print(f"Pagamento: {event.forma_pagamento}")
        
        # Conectar ao RabbitMQ
        credentials = pika.PlainCredentials(RABBITMQ_USER, RABBITMQ_PASSWORD)
        connection = pika.BlockingConnection(
            pika.ConnectionParameters(
                host=RABBITMQ_HOST,
                port=RABBITMQ_PORT,
                credentials=credentials
            )
        )
        channel = connection.channel()
        
        # Declarar a fila
        channel.queue_declare(queue='corrida_finalizada')
        
        # Publicar a mensagem
        message = event.model_dump_json()
        channel.basic_publish(
            exchange='',
            routing_key='corrida_finalizada',
            body=message,
            properties=pika.BasicProperties(
                delivery_mode=2  # Mensagem persistente
            )
        )
        
        print(f"? Evento publicado com sucesso!")
        print(f"{'='*60}\n")
        
        # Fechar conexão
        connection.close()
        
    except Exception as e:
        print(f"?? Aviso ao publicar evento: {e}")
        print(f"A corrida foi salva no MongoDB mesmo sem publicar no RabbitMQ")