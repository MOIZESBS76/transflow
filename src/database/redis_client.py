import redis
import unicodedata
import os

REDIS_HOST = os.getenv("REDIS_HOST", "localhost")
REDIS_PORT = int(os.getenv("REDIS_PORT", 6379))

redis_conn = None

def get_redis_connection():
    """Obtém conexão com Redis"""
    global redis_conn
    if redis_conn is None:
        redis_conn = redis.Redis(
            host=REDIS_HOST,
            port=REDIS_PORT,
            decode_responses=True
        )
    return redis_conn

def normalizar_nome(nome: str) -> str:
    """
    Normaliza o nome removendo acentos
    João → joao
    """
    # Remove acentos usando NFD (decomposição)
    nome_nfd = unicodedata.normalize('NFD', nome)
    # Remove caracteres diacríticos
    nome_sem_acento = ''.join(char for char in nome_nfd if unicodedata.category(char) != 'Mn')
    # Converte para minúsculas
    return nome_sem_acento.lower()

def inicializar_saldos():
    """Inicializa os saldos dos motoristas no Redis"""
    try:
        redis_connection = get_redis_connection()
        motoristas = {
            "carla": 100.0,
            "joao": 200.0,
            "maria": 150.0
        }
        
        for motorista, saldo in motoristas.items():
            chave = f"saldo:{motorista}"
            redis_connection.set(chave, saldo)
            print(f"✅ Saldo inicial {motorista}: R$ {saldo}")
            
    except Exception as e:
        print(f"❌ Erro ao inicializar saldos: {e}")

def get_saldo_motorista(motorista: str) -> float:
    """Obtém o saldo do motorista no Redis"""
    try:
        redis_conn = get_redis_connection()
        # Normalizar o nome
        nome_normalizado = normalizar_nome(motorista)
        chave = f"saldo:{nome_normalizado}"
        
        saldo = redis_conn.get(chave)
        
        if saldo is None:
            print(f"⚠️ Motorista '{motorista}' (normalizado: '{nome_normalizado}') não encontrado")
            return None
        
        return float(saldo)
    except Exception as e:
        print(f"❌ Erro ao obter saldo: {e}")
        return None

def incrementar_saldo_motorista(motorista: str, valor: float) -> float:
    """Incrementa o saldo do motorista no Redis"""
    try:
        redis_conn = get_redis_connection()
        # Normalizar o nome
        nome_normalizado = normalizar_nome(motorista)
        chave = f"saldo:{nome_normalizado}"
        
        # INCRBYFLOAT incrementa o valor de forma atômica
        novo_saldo = redis_conn.incrbyfloat(chave, valor)
        return float(novo_saldo)
    except Exception as e:
        print(f"❌ Erro ao incrementar saldo: {e}")
        return None

def close_redis():
    """Fecha conexão com Redis"""
    global redis_conn
    if redis_conn:
        redis_conn.close()
        redis_conn = None