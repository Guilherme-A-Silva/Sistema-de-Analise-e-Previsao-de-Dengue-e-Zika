# Guia de Importação de Dados Reais

Este guia explica como importar dados reais de dengue e Zika no sistema.

## Fontes de Dados

### 1. Dados Epidemiológicos

#### SINAN (Sistema de Informação de Agravos de Notificação)
- **Fonte**: Ministério da Saúde / Secretarias de Saúde
- **Acesso**: Solicitar dados através das secretarias municipais/estaduais de saúde
- **Formato**: Geralmente CSV ou Excel

#### DataSUS
- **URL**: https://datasus.saude.gov.br/
- **Dados**: TABNET, DATASUS
- **Nota**: Pode ser necessário processar os dados antes de importar

#### Secretarias Municipais
- Contatar diretamente as secretarias de saúde de:
  - Mossoró/RN
  - Natal/RN
  - Araraquara/SP
  - Outros municípios de interesse

### 2. Dados Ambientais

#### INMET (Instituto Nacional de Meteorologia)
- **URL**: https://portal.inmet.gov.br/
- **Dados**: Temperatura, umidade, precipitação
- **API**: Disponível para acesso programático

#### CPTEC/INPE
- **URL**: http://www.cptec.inpe.br/
- **Dados**: Dados meteorológicos históricos

### 3. Dados Socioeconômicos

#### IBGE
- **URL**: https://www.ibge.gov.br/
- **Dados**: Censo, PNAD, IDH
- **Formato**: CSV, Excel

## Formatos de Arquivos Aceitos

### CSV - Casos de Dengue/Zika

Exemplo de formato esperado:

```csv
data_notificacao,data_sintomas,tipo_doenca,status,idade,sexo,latitude,longitude,bairro
2024-01-15,2024-01-10,DENGUE,CONFIRMADO,35,M,-5.1875,-37.3441,Centro
2024-01-16,2024-01-11,ZIKA,CONFIRMADO,28,F,-5.1880,-37.3450,Alto da Conceição
```

**Colunas aceitas:**
- `data_notificacao` ou `data` ou `dt_notificacao` (obrigatório)
- `data_sintomas` (opcional)
- `tipo_doenca` ou `doenca` (DENGUE, ZIKA, CHIKUNGUNYA)
- `status` ou `classificacao` (CONFIRMADO, SUSPEITO, DESCARTADO)
- `idade` (número)
- `sexo` (M ou F)
- `latitude` (número decimal)
- `longitude` (número decimal)
- `bairro` (texto)
- `observacoes` (texto)
- `codigo_ibge` (para criar município se não existir)

### JSON - Casos de Dengue/Zika

```json
{
  "casos": [
    {
      "data_notificacao": "2024-01-15",
      "data_sintomas": "2024-01-10",
      "tipo_doenca": "DENGUE",
      "status": "CONFIRMADO",
      "idade": 35,
      "sexo": "M",
      "latitude": -5.1875,
      "longitude": -37.3441,
      "bairro": "Centro"
    }
  ]
}
```

## Comandos de Importação

### 1. Importar Casos de Dengue/Zika

```bash
# CSV
python manage.py importar_casos dados_casos.csv \
    --formato csv \
    --municipio "Mossoró" \
    --estado RN

# JSON
python manage.py importar_casos dados_casos.json \
    --formato json \
    --municipio "Mossoró" \
    --estado RN

# Com delimitador diferente (ponto e vírgula)
python manage.py importar_casos dados_casos.csv \
    --formato csv \
    --delimiter ";" \
    --municipio "Mossoró"
```

### 2. Importar Variáveis Ambientais

```bash
# CSV de temperatura/umidade
python manage.py importar_variaveis_ambientais dados_clima.csv \
    --municipio "Mossoró" \
    --estado RN
```

**Formato CSV esperado:**
```csv
data,tipo,valor,unidade
2024-01-15,TEMPERATURA,28.5,°C
2024-01-15,UMIDADE,75,%
2024-01-15,PRECIPITACAO,15.2,mm
```

### 3. Gerar Agregações

Após importar casos individuais, gere agregações:

```bash
# Agregações diárias
python manage.py gerar_agregacoes \
    --municipio "Mossoró" \
    --periodo DIARIO

# Agregações semanais
python manage.py gerar_agregacoes \
    --municipio "Mossoró" \
    --periodo SEMANAL

# Agregações mensais
python manage.py gerar_agregacoes \
    --municipio "Mossoró" \
    --periodo MENSAL

# Processar todos os municípios
python manage.py gerar_agregacoes --periodo DIARIO

# Recriar agregações existentes
python manage.py gerar_agregacoes \
    --municipio "Mossoró" \
    --periodo DIARIO \
    --recriar
```

## Exemplo Completo de Fluxo

```bash
# 1. Ativar ambiente virtual
cd backend
.\venv\Scripts\Activate.ps1

# 2. Importar casos de Mossoró
python manage.py importar_casos dados_mossoro_2024.csv \
    --formato csv \
    --municipio "Mossoró" \
    --estado RN

# 3. Importar casos de Natal
python manage.py importar_casos dados_natal_2024.csv \
    --formato csv \
    --municipio "Natal" \
    --estado RN

# 4. Importar dados climáticos
python manage.py importar_variaveis_ambientais clima_mossoro_2024.csv \
    --municipio "Mossoró"

# 5. Gerar agregações diárias para todos os municípios
python manage.py gerar_agregacoes --periodo DIARIO

# 6. Verificar dados no admin
# Acesse http://localhost:8000/admin
```

## Scripts de Preparação de Dados

### Converter Excel para CSV

Se você tiver dados em Excel, converta para CSV:

```python
# converter_excel.py
import pandas as pd

# Ler Excel
df = pd.read_excel('dados.xlsx')

# Salvar como CSV
df.to_csv('dados.csv', index=False, encoding='utf-8')
```

### Processar Dados do DataSUS

Os dados do DataSUS podem precisar de processamento:

```python
# processar_datasus.py
import pandas as pd

df = pd.read_csv('dados_datasus.csv', encoding='latin-1', sep=';')

# Renomear colunas
df = df.rename(columns={
    'DT_NOTIFIC': 'data_notificacao',
    'NU_IDADE_N': 'idade',
    'CS_SEXO': 'sexo',
    # ... outros mapeamentos
})

# Converter datas
df['data_notificacao'] = pd.to_datetime(df['data_notificacao'], format='%d/%m/%Y')

# Salvar
df.to_csv('dados_processados.csv', index=False, encoding='utf-8')
```

## Verificação dos Dados Importados

```bash
# Verificar casos importados
python manage.py shell
```

```python
from api.models import CasoDengue, Municipio, AgregacaoCasos

# Contar casos por município
for m in Municipio.objects.all():
    total = CasoDengue.objects.filter(municipio=m).count()
    print(f"{m.nome}: {total} casos")

# Verificar agregações
AgregacaoCasos.objects.filter(periodo='DIARIO').count()

# Verificar período de dados
from django.db.models import Min, Max
CasoDengue.objects.aggregate(
    primeira_data=Min('data_notificacao'),
    ultima_data=Max('data_notificacao')
)
```

## Dicas

1. **Sempre valide os dados antes de importar** - Verifique formato de datas, valores nulos, etc.

2. **Importe em lotes** - Se tiver muitos dados, divida em arquivos menores

3. **Faça backup** - Antes de importar grandes volumes, faça backup do banco

4. **Use transações** - Os comandos já usam transações automaticamente

5. **Verifique encoding** - Dados brasileiros podem estar em ISO-8859-1, use `--encoding latin-1` se necessário

## Problemas Comuns

### Erro de encoding
```bash
# Use encoding diferente
python manage.py importar_casos dados.csv --encoding latin-1
```

### Datas em formato incorreto
Verifique o formato das datas no arquivo. Formatos aceitos:
- `YYYY-MM-DD` (2024-01-15)
- `DD/MM/YYYY` (15/01/2024)
- `DD-MM-YYYY` (15-01-2024)

### Município não encontrado
O comando criará o município automaticamente se você especificar `--municipio`, ou se o CSV tiver coluna `municipio`.

## Próximos Passos

Após importar os dados:
1. Gere as agregações com `gerar_agregacoes`
2. Verifique os dados no admin Django
3. Teste as APIs: `http://localhost:8000/api/casos/`
4. Treine modelos ML com os dados reais

