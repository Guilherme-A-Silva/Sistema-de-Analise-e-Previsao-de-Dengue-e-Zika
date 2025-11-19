# Frontend Flutter - Sistema de Dengue e Zika

## ⚠️ Instalação do Flutter

**O Flutter precisa ser instalado primeiro!**

Veja os guias de instalação:
- **`INSTALACAO_FLUTTER.md`** - Guia completo de instalação do Flutter no Windows
- **`README_INSTALACAO.md`** - Guia rápido e resumo

### Passos Rápidos:

1. **Instalar Flutter:**
   - Baixe de: https://docs.flutter.dev/get-started/install/windows
   - Extraia para `C:\src\flutter`
   - Adicione `C:\src\flutter\bin` ao PATH do Windows
   - Reinicie o PowerShell
   - Execute `flutter doctor` para verificar

2. **Instalar dependências do projeto:**
```bash
cd frontend
flutter pub get
```

3. Configure a URL da API no arquivo `lib/services/api_service.dart`:
```dart
static const String baseUrl = 'http://SEU_IP:8000/api';
static const String mlBaseUrl = 'http://SEU_IP:8000/ml';
```

4. Execute o aplicativo:
```bash

```

## Estrutura do Projeto

- `lib/models/`: Modelos de dados
  - `municipio.dart`: Modelo de município
  - `caso_dengue.dart`: Modelo de caso
  - `estatisticas.dart`: Modelos de estatísticas e hotspots
  - `predicao.dart`: Modelos de predição e ML

- `lib/services/`: Serviços de API
  - `api_service.dart`: Cliente HTTP para comunicação com backend

- `lib/providers/`: Gerenciamento de estado
  - `municipios_provider.dart`: Estado dos municípios
  - `casos_provider.dart`: Estado dos casos
  - `ml_provider.dart`: Estado dos modelos ML

- `lib/screens/`: Telas do aplicativo
  - `home_screen.dart`: Tela principal com navegação
  - `dashboard_screen.dart`: Dashboard com resumo
  - `mapa_screen.dart`: Mapa georreferenciado
  - `estatisticas_screen.dart`: Gráficos e estatísticas
  - `predicoes_screen.dart`: Predições ML

## Funcionalidades

- Visualização de casos em mapa georreferenciado
- Identificação de hotspots (áreas de maior concentração)
- Estatísticas e gráficos
- Treinamento de modelos LSTM
- Predições de casos futuros
- Comparativos entre municípios

