# Guia Rápido de Início

## Pré-requisitos

- Python 3.8+
- PostgreSQL com PostGIS
- Flutter 3.0+
- Node.js (opcional, para ferramentas)

## Configuração Rápida

### 1. Backend (Django)

```bash
cd backend

# Criar ambiente virtual
python -m venv venv
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows

# Instalar dependências
pip install -r requirements.txt

# Configurar banco de dados
# Edite o arquivo .env com suas credenciais do PostgreSQL

# Executar migrações
python manage.py makemigrations
python manage.py migrate

# Criar superusuário
python manage.py createsuperuser

# (Opcional) Criar dados de exemplo
python manage.py shell
# Execute: exec(open('scripts/create_initial_data.py').read())

# Iniciar servidor
python manage.py runserver
```

O backend estará disponível em: http://localhost:8000
Admin: http://localhost:8000/admin

### 2. Frontend (Flutter)

```bash
cd frontend

# Instalar dependências
flutter pub get

# Configurar URL da API
# Edite lib/services/api_service.dart e altere:
# static const String baseUrl = 'http://SEU_IP:8000/api';

# Executar aplicativo
flutter run
```

## Estrutura de URLs

### Backend API
- `/api/municipios/` - Municípios
- `/api/casos/` - Casos de dengue/Zika
- `/api/casos/estatisticas/` - Estatísticas
- `/api/casos/georreferenciamento/` - Dados para mapa
- `/api/casos/hotspots/` - Áreas de maior concentração
- `/ml/modelos/` - Modelos ML
- `/ml/modelos/treinar_lstm/` - Treinar modelo
- `/ml/modelos/{id}/prever/` - Fazer predição

### Frontend
- Dashboard - Resumo geral
- Mapa - Visualização georreferenciada
- Estatísticas - Gráficos e análises
- Predições - ML e predições

## Primeiros Passos

1. **Configurar Banco de Dados**: Certifique-se de que o PostgreSQL está rodando e criou o banco de dados
2. **Executar Migrações**: `python manage.py migrate`
3. **Criar Dados Iniciais**: Use o script `scripts/create_initial_data.py`
4. **Acessar Admin**: Crie um superusuário e acesse `/admin` para gerenciar dados
5. **Configurar API no Flutter**: Ajuste a URL no `api_service.dart`
6. **Testar Aplicativo**: Execute o Flutter e teste as funcionalidades

## Troubleshooting

### Erro de conexão com banco
- Verifique se o PostgreSQL está rodando
- Confirme as credenciais no arquivo `.env`
- Certifique-se de que o banco de dados foi criado

### Erro no Flutter (API não encontrada)
- Verifique se o backend está rodando
- Confirme a URL no `api_service.dart`
- Para Android/iOS, use o IP da máquina, não `localhost`

### Erro ao treinar modelo LSTM
- Certifique-se de ter dados suficientes (pelo menos 60 registros)
- Verifique se o TensorFlow está instalado corretamente
- Confirme que há espaço em disco para salvar os modelos

## Próximos Passos

1. Importar dados reais de sistemas de saúde pública
2. Configurar coleta automática de dados ambientais
3. Treinar modelos com dados históricos
4. Personalizar visualizações conforme necessário
5. Implementar autenticação e autorização (se necessário)

