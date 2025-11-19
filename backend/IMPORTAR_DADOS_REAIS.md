# Guia Completo - Importar Dados Reais

Este guia explica como importar dados reais de todas as fontes disponíveis.

## 🚀 Início Rápido

### Opção 1: Importação Automática (Recomendado)

```powershell
cd backend
.\venv\Scripts\Activate.ps1

# Criar diretório para dados
mkdir dados

# Coloque seus arquivos CSV/JSON na pasta dados/

# Importar tudo automaticamente
python manage.py importar_todos_dados --diretorio-dados dados
```

### Opção 2: Importação Manual por Tipo

```powershell
# 1. Importar casos
python manage.py importar_casos dados/casos_mossoro.csv --municipio "Mossoró" --estado RN

# 2. Importar clima
python manage.py importar_variaveis_ambientais dados/clima.csv --municipio "Mossoró"

# 3. Gerar agregações
python manage.py gerar_agregacoes --periodo DIARIO
```

## 📊 Fontes de Dados

### 1. Dados Epidemiológicos (Dengue/Zika)

#### A. DataSUS (Recomendado)

**Como obter:**
1. Acesse: https://datasus.saude.gov.br/
2. Vá em: Informações de Saúde (TABNET)
3. Escolha: Epidemiológicas e Morbidade → Doenças de Notificação
4. Selecione: Dengue ou Zika
5. Escolha período e região
6. Exporte como CSV ou DBC

**Importar:**
```powershell
# Para CSV
python manage.py importar_casos dados/datasus_dengue.csv --municipio "Mossoró" --estado RN --delimiter ";" --encoding latin-1

# Para DBC (requer: pip install pyreadstat)
python manage.py buscar_dados_datasus dados/datasus.dbc --formato dbc
```

**Script auxiliar:**
```powershell
python scripts/download_datasus.py
```

#### B. Secretarias Municipais de Saúde

**Como obter:**
- Contatar diretamente as secretarias de:
  - Mossoró/RN: Secretaria Municipal de Saúde
  - Natal/RN: Secretaria Municipal de Saúde
  - Araraquara/SP: Secretaria Municipal de Saúde

**Formato esperado:**
- CSV com colunas: data_notificacao, tipo_doenca, status, idade, sexo, bairro, etc.

#### C. SINAN (Sistema de Informação de Agravos de Notificação)

**Acesso:**
- Portal: http://portalsinan.saude.gov.br/
- Requer credenciais ou solicitação formal

### 2. Dados Meteorológicos (INMET)

**Como obter:**
1. Acesse: https://portal.inmet.gov.br/
2. Vá em: Dados Históricos
3. Escolha estação:
   - Mossoró: A338
   - Natal: A401
4. Selecione período
5. Baixe dados

**Importar:**
```powershell
# De arquivo
python manage.py buscar_dados_inmet --municipio "Mossoró" --arquivo dados/clima_mossoro.csv

# Da API (se disponível)
python manage.py buscar_dados_inmet --municipio "Mossoró" --estacao A338 --data-inicio 2024-01-01
```

**Script auxiliar:**
```powershell
python scripts/download_inmet.py
```

### 3. Dados Socioeconômicos (IBGE)

**Como obter:**
1. Acesse: https://www.ibge.gov.br/
2. Vá em: Cidades@ ou SIDRA
3. Baixe dados de:
   - População
   - IDH
   - Renda
   - Cobertura de serviços

**Importar manualmente:**
Os dados do IBGE geralmente são anuais. Você pode criar um script personalizado ou importar via admin Django.

## 📁 Estrutura de Diretórios Recomendada

```
backend/
├── dados/                    # Coloque seus arquivos aqui
│   ├── casos/
│   │   ├── mossoro_2024.csv
│   │   ├── natal_2024.csv
│   │   └── datasus_dengue.csv
│   ├── clima/
│   │   ├── clima_mossoro.csv
│   │   └── inmet_2024.csv
│   └── socioeconomicos/
│       └── ibge_dados.csv
└── ...
```

## 🔄 Fluxo Completo de Importação

### Passo 1: Preparar Dados

```powershell
# Criar estrutura de diretórios
mkdir dados
mkdir dados\casos
mkdir dados\clima
```

### Passo 2: Baixar Dados

- **DataSUS**: Use o script `python scripts/download_datasus.py`
- **INMET**: Use o script `python scripts/download_inmet.py`
- **Secretarias**: Solicite diretamente

### Passo 3: Importar Tudo

```powershell
# Importação automática de todos os arquivos
python manage.py importar_todos_dados --diretorio-dados dados

# Ou especificar municípios
python manage.py importar_todos_dados --diretorio-dados dados --municipios "Mossoró" "Natal"
```

### Passo 4: Verificar

```powershell
# Verificar no admin
python manage.py runserver
# Acesse: http://localhost:8000/admin

# Ou via API
# http://localhost:8000/api/casos/
# http://localhost:8000/api/casos/estatisticas/
```

## 📝 Formatos de Arquivo Aceitos

### Casos de Dengue/Zika (CSV)

```csv
data_notificacao,data_sintomas,tipo_doenca,status,idade,sexo,latitude,longitude,bairro
2024-01-15,2024-01-10,DENGUE,CONFIRMADO,35,M,-5.1875,-37.3441,Centro
2024-01-16,2024-01-11,ZIKA,CONFIRMADO,28,F,-5.1880,-37.3450,Alto da Conceição
```

### Dados Climáticos (CSV)

```csv
data,tipo,valor,unidade
2024-01-15,TEMPERATURA,28.5,°C
2024-01-15,UMIDADE,75,%
2024-01-15,PRECIPITACAO,15.2,mm
```

## 🛠️ Comandos Disponíveis

### Importação de Casos
```powershell
python manage.py importar_casos arquivo.csv --municipio "Nome" --estado RN
python manage.py importar_casos arquivo.json --formato json --municipio "Nome"
python manage.py buscar_dados_datasus arquivo.dbc --formato dbc
```

### Importação de Clima
```powershell
python manage.py importar_variaveis_ambientais arquivo.csv --municipio "Nome"
python manage.py buscar_dados_inmet --municipio "Nome" --arquivo arquivo.csv
```

### Agregações
```powershell
python manage.py gerar_agregacoes --periodo DIARIO
python manage.py gerar_agregacoes --municipio "Nome" --periodo SEMANAL
python manage.py gerar_agregacoes --periodo MENSAL --recriar
```

### Importação Completa
```powershell
python manage.py importar_todos_dados --diretorio-dados dados
python manage.py importar_todos_dados --diretorio-dados dados --municipios "Mossoró" "Natal"
```

## ⚙️ Configurações Avançadas

### Encoding de Arquivos

Dados brasileiros geralmente usam `latin-1`:

```powershell
python manage.py importar_casos dados.csv --encoding latin-1 --municipio "Nome"
```

### Delimitadores

Para arquivos com ponto e vírgula:

```powershell
python manage.py importar_casos dados.csv --delimiter ";" --municipio "Nome"
```

### Processar Múltiplos Arquivos

```powershell
# Coloque todos os arquivos na pasta dados/casos/
# O comando importar_todos_dados processará automaticamente
python manage.py importar_todos_dados --diretorio-dados dados
```

## 🔍 Verificação e Validação

### Verificar Dados Importados

```powershell
python manage.py shell
```

```python
from api.models import CasoDengue, Municipio, AgregacaoCasos, VariavelAmbiental

# Contar casos por município
for m in Municipio.objects.all():
    casos = CasoDengue.objects.filter(municipio=m).count()
    agregacoes = AgregacaoCasos.objects.filter(municipio=m).count()
    clima = VariavelAmbiental.objects.filter(municipio=m).count()
    print(f"{m.nome}: {casos} casos, {agregacoes} agregações, {clima} dados climáticos")

# Verificar período de dados
from django.db.models import Min, Max
stats = CasoDengue.objects.aggregate(
    primeira=Min('data_notificacao'),
    ultima=Max('data_notificacao'),
    total=Count('id')
)
print(stats)
```

## 📚 Recursos Adicionais

### Links Úteis

- **DataSUS**: https://datasus.saude.gov.br/
- **TABNET**: http://tabnet.datasus.gov.br/
- **SINAN**: http://portalsinan.saude.gov.br/
- **INMET**: https://portal.inmet.gov.br/
- **IBGE**: https://www.ibge.gov.br/

### Scripts Auxiliares

```powershell
# Guia de download do DataSUS
python scripts/download_datasus.py

# Guia de download do INMET
python scripts/download_inmet.py
```

## ❓ Problemas Comuns

### Erro de encoding
```powershell
# Use encoding latin-1
python manage.py importar_casos dados.csv --encoding latin-1
```

### Arquivo muito grande
Divida em arquivos menores ou processe em lotes.

### Datas em formato incorreto
O sistema aceita: `YYYY-MM-DD`, `DD/MM/YYYY`, `DD-MM-YYYY`

### Município não encontrado
O sistema criará automaticamente se você especificar `--municipio`.

## 🎯 Próximos Passos

Após importar os dados:

1. **Gerar agregações**: `python manage.py gerar_agregacoes --periodo DIARIO`
2. **Treinar modelos ML**: Use a interface web ou API
3. **Visualizar dados**: Acesse o frontend Flutter
4. **Análises**: Use as APIs de estatísticas

## 📞 Suporte

Se encontrar problemas:
1. Verifique os logs de erro
2. Consulte `IMPORTAR_DADOS.md` para detalhes
3. Verifique o formato dos arquivos com os exemplos em `exemplos/`

