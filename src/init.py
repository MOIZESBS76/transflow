import sys
import os

# Adicionar o diretório raiz ao path
sys.path.insert(0, '/app')

from src.database.redis_client import inicializar_saldos

def initialize():
    """Inicializa o TransFlow"""
    print("\n" + "="*60)
    print("🎯 INICIANDO TRANSFLOW...")
    print("="*60)
    try:
        inicializar_saldos()
        print("="*60)
        print("✅ TRANSFLOW INICIADO COM SUCESSO!")
        print("="*60 + "\n")
    except Exception as e:
        print(f"❌ ERRO NA INICIALIZAÇÃO: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    initialize()