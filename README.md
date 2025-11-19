# Sistema de Análise e Previsão de Dengue e Zika

Sistema completo para análise, georreferenciamento e predição de casos de dengue e Zika utilizando Django (backend) e Flutter (frontend).

## Objetivos

- Apresentar variáveis independentes significativas para mudança de tendência e regressão da curva de casos
- Realizar mapeamento de eventos locais/regionais e compreensão da dinâmica sazonal
- Georreferenciamento de maior proliferação do mosquito
- Implementar fluxo de trabalho baseado em aprendizado de máquina
- Desenvolvimento de sistema georreferenciado de pontos de maior reporte
- Realizar comparativos com dados de diferentes municípios

## Estrutura do Projeto

```
Dengue/
├── backend/                    # Django REST API
│   ├── api/                   # API de dados (casos, variáveis, etc)
│   │   └── management/         # Comandos de importação
│   │       └── commands/      # Scripts de importação de dados
│   ├── ml_models/             # Modelos de Machine Learning
│   ├── scripts/               # Scripts auxiliares
│   ├── exemplos/              # Exemplos de arquivos de dados
│   ├── dados/                 # Diretório para dados reais (criar)
│   └── dengue_system/         # Configurações Django
└── frontend/                   # Aplicativo Flutter
    └── lib/
        ├── models/             # Modelos de dados
        ├── services/           # Serviços de API
        ├── providers/          # Gerenciamento de estado
        └── screens/            # Telas do aplicativo
```

## Tecnologias

### Backend
- Django 4.2
- Django REST Framework
- SQLite (padrão) ou PostgreSQL (opcional)
- TensorFlow/Keras para modelos LSTM
- Pandas/NumPy para análise de dados
- Pyreadstat para processar arquivos DBC do DataSUS
- Requests para acesso a APIs externas

### Frontend
- Flutter 3.0+
- Flutter Map para visualização georreferenciada (web)
- FL Chart para gráficos
- Provider para gerenciamento de estado

## Instalação

### Backend

1. Entre no diretório backend:
```bash
cd backend
```

2. Crie um ambiente virtual:
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows
```

3. Instale as dependências:
```bash
pip install --upgrade pip setuptools wheel
pip install -r requirements.txt
```

4. Configure o banco de dados. Por padrão, o sistema usa SQLite (mais simples). Para PostgreSQL, edite `dengue_system/settings.py` e crie um arquivo `.env`:
```env
SECRET_KEY=sua-chave-secreta
DEBUG=True
DB_NAME=dengue_db
DB_USER=postgres
DB_PASSWORD=senha
DB_HOST=localhost
DB_PORT=5432
```

5. Execute as migrações:
```bash
python manage.py makemigrations
python manage.py migrate
```

6. Crie um superusuário:
```bash
python manage.py createsuperuser
```

7. Execute o servidor:
```bash
python manage.py runserver
```

### Frontend

1. Entre no diretório frontend:
```bash
cd frontend
```

2. Instale as dependências:
```bash
flutter pub get
```

3. Configure a URL da API em `lib/services/api_service.dart`

4. Execute o aplicativo:
```bash
flutter run
```

## Funcionalidades Principais

### Backend (API REST)

- **CRUD de Dados**:
  - Municípios
  - Casos de dengue/Zika
  - Variáveis ambientais (temperatura, umidade, etc)
  - Variáveis socioeconômicas
  - Dados de limpeza pública

- **Importação de Dados**:
  - Importação de dados do DataSUS (CSV e DBC)
  - Importação de dados do INMET (clima)
  - Importação de arquivos CSV/JSON personalizados
  - Geração automática de agregações (diárias, semanais, mensais)

- **Análises**:
  - Estatísticas agregadas
  - Georreferenciamento de casos
  - Identificação de hotspots
  - Séries temporais

- **Machine Learning**:
  - Treinamento de modelos LSTM
  - Predições de casos futuros
  - Avaliação de modelos

### Frontend (Flutter)

- **Dashboard**: Resumo geral de casos e modelos
- **Mapa**: Visualização georreferenciada de casos e hotspots
- **Estatísticas**: Gráficos e análises comparativas
- **Predições**: Treinamento de modelos e visualização de predições

## Endpoints da API

### Dados
- `GET /api/municipios/` - Lista municípios
- `GET /api/casos/` - Lista casos
- `GET /api/casos/estatisticas/` - Estatísticas agregadas
- `GET /api/casos/georreferenciamento/` - Casos georreferenciados
- `GET /api/casos/hotspots/` - Áreas de maior concentração

### Machine Learning
- `GET /ml/modelos/` - Lista modelos
- `POST /ml/modelos/treinar_lstm/` - Treina modelo LSTM
- `POST /ml/modelos/{id}/prever/` - Faz predições
- `GET /ml/predicoes/` - Lista predições

## 📊 Importação de Dados Reais

### Como Baixar e Importar Dados

#### 1. Dados Epidemiológicos (Dengue/Zika) - DataSUS

**Baixar dados do DataSUS:**

1. Acesse o portal DataSUS: **https://datasus.saude.gov.br/**
2. Vá em: **Informações de Saúde (TABNET)**
3. Escolha: **Epidemiológicas e Morbidade** → **Doenças de Notificação Compulsória**
4. Selecione: **Dengue** ou **Zika**
5. Escolha o período e região desejados
6. Exporte como **CSV** ou **DBC**

**Links úteis:**
- Portal DataSUS: https://datasus.saude.gov.br/
- TABNET: http://tabnet.datasus.gov.br/
- SINAN: http://portalsinan.saude.gov.br/

**Importar dados do DataSUS:**

```powershell
cd backend
.\venv\Scripts\Activate.ps1

# Para arquivo CSV do DataSUS
python manage.py buscar_dados_datasus dados/datasus_dengue.csv --delimiter ";" --encoding latin-1

# Para arquivo DBC do DataSUS (requer pyreadstat - já instalado)
python manage.py buscar_dados_datasus dados/datasus.dbc --formato dbc

# Script auxiliar com instruções interativas
python scripts/download_datasus.py
```

#### 2. Dados Meteorológicos - INMET

**Baixar dados do INMET:**

1. Acesse o portal INMET: **https://portal.inmet.gov.br/**
2. Vá em: **Dados Históricos**
3. Escolha: **Estações Convencionais** ou **Automáticas**
4. Selecione a estação:
   - **Mossoró**: A338
   - **Natal**: A401
5. Escolha o período desejado
6. Baixe os dados em CSV

**Links úteis:**
- Portal INMET: https://portal.inmet.gov.br/
- Dados Históricos: https://portal.inmet.gov.br/dadoshistoricos

**Importar dados do INMET:**

```powershell
# De arquivo baixado
python manage.py buscar_dados_inmet --municipio "Mossoró" --arquivo dados/clima_mossoro.csv

# Da API (se disponível)
python manage.py buscar_dados_inmet --municipio "Mossoró" --estacao A338 --data-inicio 2024-01-01 --data-fim 2024-12-31

# Script auxiliar com instruções interativas
python scripts/download_inmet.py
```

#### 3. Importação Automática Completa

Para importar todos os dados de uma vez:

```powershell
# 1. Criar estrutura de diretórios
mkdir dados
mkdir dados\casos
mkdir dados\clima

# 2. Colocar seus arquivos CSV/JSON/DBC nas pastas apropriadas
#    - dados/casos/ - Para dados de dengue/Zika
#    - dados/clima/ - Para dados meteorológicos

# 3. Importar tudo automaticamente
python manage.py importar_todos_dados --diretorio-dados dados

# Ou especificar municípios
python manage.py importar_todos_dados --diretorio-dados dados --municipios "Mossoró" "Natal"
```

#### 4. Gerar Agregações

Após importar os casos, gere as agregações (diárias, semanais, mensais):

```powershell
# Agregações diárias (recomendado para análises)
python manage.py gerar_agregacoes --periodo DIARIO

# Agregações semanais
python manage.py gerar_agregacoes --periodo SEMANAL

# Agregações mensais
python manage.py gerar_agregacoes --periodo MENSAL

# Para um município específico
python manage.py gerar_agregacoes --municipio "Mossoró" --periodo DIARIO

# Recriar agregações existentes (se necessário)
python manage.py gerar_agregacoes --periodo DIARIO --recriar

# Processar todos os municípios
python manage.py gerar_agregacoes --periodo DIARIO
```

### Formatos de Arquivo Aceitos

**CSV - Casos de Dengue/Zika:**
```csv
data_notificacao,data_sintomas,tipo_doenca,status,idade,sexo,latitude,longitude,bairro
2024-01-15,2024-01-10,DENGUE,CONFIRMADO,35,M,-5.1875,-37.3441,Centro
2024-01-16,2024-01-11,ZIKA,CONFIRMADO,28,F,-5.1880,-37.3450,Alto da Conceição
```

**CSV - Dados Climáticos:**
```csv
data,tipo,valor,unidade
2024-01-15,TEMPERATURA,28.5,°C
2024-01-15,UMIDADE,75,%
2024-01-15,PRECIPITACAO,15.2,mm
```

### Comandos de Importação Disponíveis

```powershell
# Importar casos de CSV/JSON
python manage.py importar_casos arquivo.csv --municipio "Mossoró" --estado RN
python manage.py importar_casos arquivo.json --formato json --municipio "Mossoró"

# Processar dados do DataSUS
python manage.py buscar_dados_datasus arquivo.csv --delimiter ";" --encoding latin-1
python manage.py buscar_dados_datasus arquivo.dbc --formato dbc

# Importar dados climáticos
python manage.py importar_variaveis_ambientais arquivo.csv --municipio "Mossoró"
python manage.py buscar_dados_inmet --municipio "Mossoró" --arquivo arquivo.csv

# Gerar agregações
python manage.py gerar_agregacoes --periodo DIARIO

# Importação completa automática
python manage.py importar_todos_dados --diretorio-dados dados
```

### Verificar Dados Importados

```powershell
# Via Admin Django
python manage.py runserver
# Acesse: http://localhost:8000/admin

# Via API
# http://localhost:8000/api/casos/
# http://localhost:8000/api/casos/estatisticas/
# http://localhost:8000/api/casos/georreferenciamento/
```

### Documentação Completa

Para mais detalhes, consulte:
- **`backend/IMPORTAR_DADOS_REAIS.md`** - Guia completo de importação
- **`backend/IMPORTAR_DADOS.md`** - Detalhes técnicos e formatos

## Metas do Projeto

1. **Coleta de Dados**: Dados de pelo menos um ano de registros
2. **Análise Epidemiológica**: Análises de séries temporais
3. **Modelos Preditivos**: Algoritmos com precisão mínima de 80%
4. **Disseminação**: Publicações e apresentações
5. **Parcerias**: Convênios com instituições

## Contribuição


## Licença


