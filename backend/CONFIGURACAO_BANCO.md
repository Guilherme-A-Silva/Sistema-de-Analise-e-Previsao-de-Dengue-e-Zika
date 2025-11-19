# Configuração do Banco de Dados

## Erro de Conexão

Se você está recebendo erros de conexão com o PostgreSQL, siga estes passos:

## 1. Verificar se o PostgreSQL está rodando

```powershell
# Verificar se o serviço está rodando
Get-Service -Name postgresql*
```

## 2. Criar o Banco de Dados

Conecte-se ao PostgreSQL e crie o banco:

```sql
-- Conecte-se ao PostgreSQL como superusuário
-- psql -U postgres

-- Criar banco de dados
CREATE DATABASE dengue_db;

-- (Opcional) Criar usuário específico
CREATE USER dengue_user WITH PASSWORD 'sua_senha';
GRANT ALL PRIVILEGES ON DATABASE dengue_db TO dengue_user;
```

## 3. Configurar o arquivo .env

Crie um arquivo `.env` no diretório `backend/` com:

```env
SECRET_KEY=sua-chave-secreta-aqui
DEBUG=True
DB_NAME=dengue_db
DB_USER=postgres
DB_PASSWORD=sua_senha_postgres
DB_HOST=localhost
DB_PORT=5432
```

**IMPORTANTE**: 
- Não use caracteres especiais na senha do PostgreSQL que possam causar problemas de encoding
- Use apenas letras, números e caracteres básicos como `_` e `-`

## 4. Testar Conexão

```powershell
cd backend
.\venv\Scripts\Activate.ps1
python manage.py check
```

## 5. Executar Migrações

```powershell
python manage.py makemigrations
python manage.py migrate
```

## Solução de Problemas

### Erro: "UnicodeDecodeError"

Isso geralmente acontece quando há caracteres especiais na senha ou configuração. 

**Solução**: 
1. Use apenas caracteres ASCII na senha do PostgreSQL
2. Verifique se não há caracteres especiais no arquivo .env
3. Certifique-se de que o arquivo .env está salvo em UTF-8

### Erro: "connection refused"

O PostgreSQL não está rodando ou a porta está incorreta.

**Solução**:
1. Inicie o serviço PostgreSQL
2. Verifique a porta (padrão: 5432)
3. Verifique se o firewall não está bloqueando

### Erro: "authentication failed"

Credenciais incorretas.

**Solução**:
1. Verifique usuário e senha no arquivo .env
2. Teste a conexão manualmente com `psql`

## Usar SQLite (Alternativa Simples)

Se não quiser usar PostgreSQL agora, você pode usar SQLite temporariamente:

1. Comente a configuração do PostgreSQL no `settings.py`
2. Descomente a configuração do SQLite:

```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}
```

**Nota**: SQLite não suporta algumas funcionalidades avançadas, mas é suficiente para desenvolvimento e testes.

