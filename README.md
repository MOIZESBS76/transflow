# 🚗 TransFlow – Sistema de Corridas Assíncronas

## 📋 Descrição Geral

**TransFlow** é um backend completo para gerenciar corridas urbanas com processamento de dados em tempo real, banco de dados não relacional e sistema de mensageria assíncrona.

### Características Principais:
- ✅ API FastAPI com endpoints RESTful
- ✅ MongoDB para persistência de corridas
- ✅ Redis para controle de saldo de motoristas
- ✅ RabbitMQ para processamento assíncrono
- ✅ FastStream para integração com broker
- ✅ Docker Compose para containerização completa
- ✅ Fluxo assíncrono de corridas em tempo real

---

## 🏗️ Arquitetura do Sistema
┌─────────────────────────────────────────────────┐ │ FastAPI (main.py) │ │ POST /corridas → Cria corrida │ │ GET /corridas → Lista corridas │ │ GET /saldo/{motorista} → Consulta saldo │ └──────────────┬──────────────────────────────────┘ │ ┌──────▼──────┐ │ producer.py │ (Publica evento) └──────┬──────┘ │ ┌──────▼──────────────┐ │ RabbitMQ Broker │ │ (corrida_finalizada)│ └──────┬──────────────┘ │ ┌──────▼──────┐ │ consumer.py │ (Consome evento) └──────┬──────┘ │ ┌────────┴────────┐ │ │ ┌──▼──┐ ┌──▼──┐ │Redis│ │Mongo│ │Saldo│ │Logs │ └─────┘ └─────┘

--- ## 📁 Estrutura do Projeto
transflow/ │ ├── src/ │ ├── main.py # API FastAPI │ ├── producer.py # Publicador de eventos │ ├── consumer.py # Consumidor de eventos │ ├── init.py # Inicialização │ ├── database/ │ │ ├── mongo_client.py # Cliente MongoDB │ │ └── redis_client.py # Cliente Redis │ └── models/ │ └── corrida_model.py # Modelo de dados │ ├── docker-compose.yml # Orquestração de containers ├── Dockerfile # Imagem Docker ├── requirements.txt # Dependências Python ├── .env # Variáveis de ambiente └── README.md # Documentação

--- ## 🚀 Instalação e Setup ### Pré-requisitos - Docker e Docker Compose instalados - Python 3.11+ (opcional, para desenvolvimento local) - Git ### Passos de Instalação **1. Clonar o repositório:** ```bash git clone https://github.com/MOIZESBS76/transflow.git cd transflow
2. Criar arquivo .env:

bash


cp .env.example .env
Ou criar manualmente transflow/.env:

MONGODB_URL=mongodb://mongo:27017 MONGODB_DB=transflow REDIS_HOST=redis REDIS_PORT=6379 RABBITMQ_HOST=rabbitmq RABBITMQ_PORT=5672 RABBITMQ_USER=guest RABBITMQ_PASSWORD=guest
3. Iniciar os containers:

bash


docker-compose up --build
Aguarde até ver:

transflow-app | ✅ TRANSFLOW INICIADO COM SUCESSO! transflow-consumer | 🚀 Consumer iniciado e aguardando eventos...
🔧 Variáveis de Ambiente
Crie um arquivo .env na raiz do projeto:

env


# MongoDB
MONGODB_URL=mongodb://mongo:27017
MONGODB_DB=transflow

# Redis
REDIS_HOST=redis
REDIS_PORT=6379

# RabbitMQ
RABBITMQ_HOST=rabbitmq
RABBITMQ_PORT=5672
RABBITMQ_USER=guest
RABBITMQ_PASSWORD=guest

# FastAPI
API_HOST=0.0.0.0
API_PORT=8000
📡 Endpoints da API
1. Criar Corrida
http


POST /corridas
Content-Type: application/json

{
  "passageiro": {
    "nome": "Beatriz Santos",
    "telefone": "92222-3333"
  },
  "motorista": {
    "nome": "João",
    "nota": 4.9
  },
  "origem": "Estação",
  "destino": "Centro",
  "valor_corrida": 75.00,
  "forma_pagamento": "Pix"
}
Resposta (201):

json


{
  "mensagem": "✅ Corrida criada e processamento iniciado",
  "id_corrida": "4dfc1c39-2fd0-49c4-ae7a-adc3c16fea2c",
  "motorista": "João",
  "valor": 75
}
2. Listar Todas as Corridas
http


GET /corridas
Resposta (200):

json


{
  "total": 5,
  "corridas": [
    {
      "id_corrida": "4dfc1c39-2fd0-49c4-ae7a-adc3c16fea2c",
      "passageiro": {
        "nome": "Beatriz Santos",
        "telefone": "92222-3333"
      },
      "motorista": {
        "nome": "João",
        "nota": 4.9
      },
      "origem": "Estação",
      "destino": "Centro",
      "valor_corrida": 75.0,
      "forma_pagamento": "Pix",
      "status": "processada"
    }
  ]
}
3. Filtrar Corridas por Forma de Pagamento
http


GET /corridas/Pix
Resposta (200):

json


{
  "forma_pagamento": "Pix",
  "total": 3,
  "corridas": [...]
}
4. Consultar Saldo do Motorista
http


GET /saldo/João
Resposta (200):

json


{
  "motorista": "João",
  "saldo": 275.0,
  "moeda": "BRL",
  "data_consulta": "2025-11-24T20:02:08.766149"
}
🧪 Testes e Uso
Usando Swagger (ReDoc)
http://localhost:8000/docs
Teste Completo de Fluxo
1. Criar uma corrida:

bash


curl -X POST http://localhost:8000/corridas \
  -H "Content-Type: application/json" \
  -d '{
    "passageiro": {"nome": "Beatriz", "telefone": "92222-3333"},
    "motorista": {"nome": "João", "nota": 4.9},
    "origem": "Estação",
    "destino": "Centro",
    "valor_corrida": 75.00,
    "forma_pagamento": "Pix"
  }'
2. Ver logs em tempo real:

bash


docker-compose logs -f
Você verá:

transflow-app | ✅ Corrida salva no MongoDB transflow-app | ✅ Evento publicado com sucesso! transflow-consumer | 📨 EVENTO RECEBIDO DO RABBITMQ transflow-consumer | ✅ Saldo de joão atualizado: R$ 275.0
3. Consultar saldo atualizado:

bash


curl http://localhost:8000/saldo/João
Resposta:

json


{
  "motorista": "João",
  "saldo": 275,
  "moeda": "BRL",
  "data_consulta": "2025-11-24T..."
}
🐳 Comandos Docker Úteis
bash


# Iniciar containers
docker-compose up --build

# Parar containers
docker-compose down

# Ver logs em tempo real
docker-compose logs -f

# Ver logs de um serviço específico
docker-compose logs -f app
docker-compose logs -f consumer
docker-compose logs -f mongo
docker-compose logs -f redis
docker-compose logs -f rabbitmq

# Remover volumes (limpar dados)
docker-compose down -v

# Reconstruir imagem
docker-compose build --no-cache

# Executar comando em container
docker-compose exec app bash
📊 Estrutura de Dados
MongoDB - Documento de Corrida
json


{
  "_id": ObjectId("..."),
  "id_corrida": "4dfc1c39-2fd0-49c4-ae7a-adc3c16fea2c",
  "passageiro": {
    "nome": "Beatriz Santos",
    "telefone": "92222-3333"
  },
  "motorista": {
    "nome": "João",
    "nota": 4.9
  },
  "origem": "Estação",
  "destino": "Centro",
  "valor_corrida": 75.0,
  "forma_pagamento": "Pix",
  "status": "processada",
  "data_criacao": "2025-11-24T20:02:00",
  "data_processamento": "2025-11-24T20:02:07",
  "saldo_motorista_atualizado": 275.0
}
Redis - Saldos dos Motoristas
saldo:carla → 100.0 saldo:joao → 275.0 saldo:maria → 225.0
RabbitMQ - Evento de Corrida Finalizada
json


{
  "id_corrida": "4dfc1c39-2fd0-49c4-ae7a-adc3c16fea2c",
  "motorista": "João",
  "valor": 75.0,
  "forma_pagamento": "Pix"
}
🔄 Fluxo de Processamento
1. Cliente faz POST /corridas ↓ 2. FastAPI cria documento no MongoDB ↓ 3. producer.py publica evento no RabbitMQ ↓ 4. Consumer recebe evento ↓ 5. Redis: saldo do motorista += valor_corrida ↓ 6. MongoDB: atualiza status para "processada" ↓ 7. Cliente consulta GET /saldo/{motorista} ↓ 8. Retorna saldo atualizado ✅
✅ Funcionalidades Implementadas
✅ POST /corridas - Criar nova corrida
✅ GET /corridas - Listar todas as corridas
✅ GET /corridas/{forma_pagamento} - Filtrar por tipo de pagamento
✅ GET /saldo/{motorista} - Consultar saldo em tempo real
✅ MongoDB - Persistência de corridas
✅ Redis - Armazenamento de saldos
✅ RabbitMQ - Fila de mensagens
✅ FastStream - Integração com broker
✅ Consumer assíncrono - Processamento automático
✅ Docker Compose - Ambiente containerizado completo
🐛 Troubleshooting
Consumer não processa eventos
bash


docker-compose logs consumer
Se mostrar erro, reinicie:

bash


docker-compose down -v
docker-compose up --build
Erro de conexão MongoDB
Aguarde 10 segundos para o MongoDB iniciar:

bash


docker-compose logs mongo
Saldo não atualiza
Verifique se o Redis está rodando:

bash


docker-compose exec redis redis-cli
> GET saldo:joao
RabbitMQ com erro de fila
Limpe tudo e reconstrua:

bash


docker-compose down -v
docker system prune -af --volumes
docker-compose up --build
📚 Tecnologias Utilizadas
Tecnologia	Versão	Uso
Python	3.11+	Backend
FastAPI	0.104+	Framework Web
MongoDB	7.0	Banco de dados NoSQL
Redis	7.2	Cache e saldos
RabbitMQ	3.12	Message Broker
FastStream	0.4+	Integração com broker
Docker	24+	Containerização
Pika	1.3+	Cliente AMQP
👨‍💻 Desenvolvedor
Moizes - TransFlow Backend

📄 Licença
Este projeto está sob licença MIT.

🤝 Contribuições
Contribuições são bem-vindas! Abra uma issue ou faça um pull request.

📞 Contato
Para dúvidas ou sugestões, abra uma issue no GitHub.

