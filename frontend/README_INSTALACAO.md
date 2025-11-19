# Guia Rápido - Frontend Flutter

## Status Atual

O Flutter **não está instalado** no seu sistema. Siga as instruções abaixo.

## Instalação Rápida

### Passo 1: Instalar Flutter

Veja o arquivo `INSTALACAO_FLUTTER.md` para instruções detalhadas.

**Resumo rápido:**
1. Baixe o Flutter SDK de: https://docs.flutter.dev/get-started/install/windows
2. Extraia para `C:\src\flutter` (ou outro local)
3. Adicione `C:\src\flutter\bin` ao PATH do Windows
4. Reinicie o PowerShell
5. Execute `flutter doctor` para verificar

### Passo 2: Instalar Dependências do Projeto

Após instalar o Flutter:

```powershell
cd frontend
flutter pub get
```

### Passo 3: Executar o Aplicativo

```powershell
# Para web (mais fácil para começar)
flutter run -d chrome

# Para Android (se tiver emulador/dispositivo)
flutter run

# Para Windows (se tiver suporte)
flutter run -d windows
```

## Configuração da API

Antes de executar, configure a URL da API no arquivo:

`lib/config/app_config.dart`

Altere as URLs conforme necessário:
- Para desenvolvimento local: `http://localhost:8000`
- Para dispositivo móvel: use o IP da sua máquina (ex: `http://192.168.1.100:8000`)

## Estrutura do Projeto

```
frontend/
├── lib/
│   ├── main.dart              # Ponto de entrada
│   ├── config/                # Configurações
│   ├── models/                # Modelos de dados
│   ├── services/              # Serviços de API
│   ├── providers/             # Gerenciamento de estado
│   └── screens/                # Telas do app
└── pubspec.yaml               # Dependências
```

## Próximos Passos

1. ✅ Instalar Flutter
2. ✅ Executar `flutter pub get`
3. ✅ Configurar URL da API
4. ✅ Executar `flutter run`
5. ✅ Testar integração com backend

## Ajuda

Se encontrar problemas:
- Veja `INSTALACAO_FLUTTER.md` para problemas de instalação
- Execute `flutter doctor` para diagnóstico
- Consulte a documentação oficial: https://docs.flutter.dev

