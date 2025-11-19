# Guia de Instalação - Resolução de Problemas

## Erro: Cannot import 'setuptools.build_meta'

Se você encontrar este erro ao instalar as dependências, siga estes passos:

### Solução 1: Atualizar setuptools primeiro (Recomendado)

```powershell
# No ambiente virtual ativado
pip install --upgrade pip setuptools wheel
pip install -r requirements.txt
```

### Solução 2: Instalar setuptools explicitamente

```powershell
pip install setuptools
pip install -r requirements.txt
```

### Solução 3: Usar versões mais recentes

Se o problema persistir, você pode tentar instalar versões mais recentes que têm wheels pré-compilados:

```powershell
pip install --upgrade pip setuptools wheel
pip install Django djangorestframework django-cors-headers django-filter
pip install psycopg2-binary python-decouple
pip install numpy pandas scikit-learn
pip install tensorflow geopy django-extensions Pillow
```

## Outros Problemas Comuns

### Erro ao instalar psycopg2-binary no Windows

Se tiver problemas com psycopg2-binary, tente:

```powershell
pip install psycopg2-binary --no-cache-dir
```

### Erro ao instalar TensorFlow

TensorFlow requer Python 3.8-3.11. Verifique sua versão:

```powershell
python --version
```

Se necessário, instale uma versão compatível do TensorFlow:

```powershell
pip install tensorflow-cpu  # Versão CPU (mais leve)
# ou
pip install tensorflow  # Versão completa
```

### Problemas com numpy/pandas

Se numpy ou pandas falharem, instale-os separadamente:

```powershell
pip install numpy --upgrade
pip install pandas --upgrade
```

## Ordem Recomendada de Instalação

Para evitar problemas de dependências, instale nesta ordem:

```powershell
# 1. Atualizar ferramentas básicas
pip install --upgrade pip setuptools wheel

# 2. Instalar Django e dependências básicas
pip install Django==4.2.7
pip install djangorestframework==3.14.0
pip install django-cors-headers==4.3.1
pip install django-filter==23.5
pip install python-decouple==3.8
pip install django-extensions==3.2.3

# 3. Instalar banco de dados
pip install psycopg2-binary==2.9.9

# 4. Instalar bibliotecas científicas
pip install numpy
pip install pandas
pip install scikit-learn

# 5. Instalar TensorFlow (pode demorar)
pip install tensorflow

# 6. Instalar bibliotecas auxiliares
pip install geopy
pip install Pillow
```

## Verificar Instalação

Após instalar, verifique se tudo está correto:

```powershell
python manage.py check
```

Se não houver erros, você pode prosseguir com as migrações:

```powershell
python manage.py makemigrations
python manage.py migrate
```

