# Scripts Auxiliares

## create_initial_data.py

Script para criar dados iniciais de exemplo no banco de dados.

### Como usar:

1. Via shell do Django:
```bash
python manage.py shell
```
Depois execute o conteúdo do arquivo ou importe:
```python
exec(open('scripts/create_initial_data.py').read())
```

2. Ou crie um comando de gerenciamento personalizado (recomendado)

### Dados criados:

- Municípios: Mossoró, Natal, Araraquara
- Agregações de casos: 90 dias de dados simulados para cada município

