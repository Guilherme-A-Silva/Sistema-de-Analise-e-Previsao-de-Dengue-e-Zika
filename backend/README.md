# Backend - Sistema de Análise de Dengue e Zika

## Instalação

1. Crie um ambiente virtual:
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# ou
venv\Scripts\activate  # Windows
```

2. Instale as dependências:
```bash
pip install -r requirements.txt
```

3. Configure o banco de dados PostgreSQL e crie um arquivo `.env` baseado em `.env.example`

4. Execute as migrações:
```bash
python manage.py makemigrations
python manage.py migrate
```

5. Crie um superusuário:
```bash
python manage.py createsuperuser
```

6. Execute o servidor:
```bash
python manage.py runserver
```

## Estrutura do Projeto

- `api/`: API REST para gerenciamento de dados
  - Models: Casos, Variáveis Ambientais, Variáveis Socioeconômicas, etc.
  - Views: Endpoints para CRUD e análises
  - Serializers: Serialização de dados

- `ml_models/`: Modelos de Machine Learning
  - LSTM para predição de casos
  - Treinamento e avaliação de modelos
  - Endpoints para predições

## Endpoints Principais

### API de Dados
- `/api/municipios/` - CRUD de municípios
- `/api/casos/` - CRUD de casos de dengue/Zika
- `/api/casos/estatisticas/` - Estatísticas agregadas
- `/api/casos/georreferenciamento/` - Casos georreferenciados
- `/api/casos/hotspots/` - Áreas de maior concentração
- `/api/variaveis-ambientais/` - Variáveis ambientais
- `/api/variaveis-socioeconomicas/` - Variáveis socioeconômicas
- `/api/agregacoes/serie_temporal/` - Séries temporais

### API de ML
- `/ml/modelos/` - CRUD de modelos
- `/ml/modelos/treinar_lstm/` - Treinar modelo LSTM
- `/ml/modelos/{id}/prever/` - Fazer predições
- `/ml/predicoes/` - Histórico de predições

