# Instalação do Flutter no Windows

## Opção 1: Instalação Manual (Recomendado)

### 1. Baixar o Flutter SDK

1. Acesse: https://docs.flutter.dev/get-started/install/windows
2. Baixe o Flutter SDK (arquivo ZIP)
3. Extraia para um local permanente (ex: `C:\src\flutter`)
   - **IMPORTANTE**: Não extraia em `C:\Program Files\` (requer privilégios administrativos)

### 2. Adicionar ao PATH

1. Abra "Variáveis de Ambiente" no Windows:
   - Pressione `Win + R`
   - Digite `sysdm.cpl` e pressione Enter
   - Vá em "Avançado" > "Variáveis de Ambiente"

2. Em "Variáveis do sistema", encontre `Path` e clique em "Editar"

3. Clique em "Novo" e adicione o caminho do Flutter:
   ```
   C:\src\flutter\bin
   ```
   (Ajuste o caminho conforme onde você extraiu o Flutter)

4. Clique em "OK" em todas as janelas

5. **Reinicie o PowerShell/Terminal** para que as mudanças tenham efeito

### 3. Verificar Instalação

Abra um novo PowerShell e execute:

```powershell
flutter doctor
```

Este comando verifica se tudo está configurado corretamente.

## Opção 2: Usar Chocolatey (Mais Rápido)

Se você tem o Chocolatey instalado:

```powershell
choco install flutter
```

Depois, reinicie o PowerShell e execute `flutter doctor`.

## Opção 3: Usar Git (Para Desenvolvedores)

```powershell
# Clonar o repositório do Flutter
cd C:\src
git clone https://github.com/flutter/flutter.git -b stable

# Adicionar ao PATH (temporariamente nesta sessão)
$env:PATH += ";C:\src\flutter\bin"

# Verificar
flutter doctor
```

## Após a Instalação

1. **Verificar instalação:**
   ```powershell
   flutter doctor
   ```

2. **Aceitar licenças:**
   ```powershell
   flutter doctor --android-licenses
   ```

3. **Instalar dependências do projeto:**
   ```powershell
   cd frontend
   flutter pub get
   ```

## Requisitos Adicionais

### Para Android:
- Android Studio
- Android SDK
- Emulador Android (opcional)

### Para iOS (apenas no macOS):
- Xcode
- CocoaPods

### Para Web:
- Chrome (já vem instalado)

## Verificar se Funcionou

Após instalar e configurar o PATH, feche e abra um novo PowerShell, depois:

```powershell
flutter --version
flutter doctor
```

Se ambos funcionarem, você está pronto!

## Problemas Comuns

### "flutter não é reconhecido"
- Certifique-se de que adicionou o Flutter ao PATH
- **Reinicie o PowerShell/Terminal**
- Verifique se o caminho está correto

### "Android licenses not accepted"
```powershell
flutter doctor --android-licenses
```

### "No devices found"
- Para Android: Inicie um emulador ou conecte um dispositivo
- Para Web: Use `flutter run -d chrome`
- Para Windows: Use `flutter run -d windows`

## Links Úteis

- Documentação oficial: https://docs.flutter.dev
- Guia de instalação: https://docs.flutter.dev/get-started/install/windows
- Troubleshooting: https://docs.flutter.dev/get-started/install/windows#troubleshooting

