"""
Script para testar a importação de dados de exemplo
Execute: python manage.py shell < testar_importacao.py
ou: python manage.py importar_casos exemplos/exemplo_casos.csv --municipio "Mossoró" --estado RN
"""
from api.models import Municipio, CasoDengue, AgregacaoCasos
from api.management.commands.importar_casos import Command as ImportarCasos
from api.management.commands.gerar_agregacoes import Command as GerarAgregacoes
from django.core.management import call_command

# Criar município de teste se não existir
municipio, created = Municipio.objects.get_or_create(
    nome='Mossoró',
    estado='RN',
    defaults={
        'codigo_ibge': '2408003',
        'latitude': -5.1875,
        'longitude': -37.3441,
        'populacao': 300000
    }
)

if created:
    print(f"Município {municipio.nome} criado")
else:
    print(f"Município {municipio.nome} já existe")

# Testar importação de exemplo
print("\nTestando importação de casos de exemplo...")
try:
    call_command('importar_casos', 'exemplos/exemplo_casos.csv', 
                 municipio='Mossoró', estado='RN', formato='csv')
    print("✓ Importação de casos concluída")
except Exception as e:
    print(f"✗ Erro na importação: {e}")

# Verificar casos importados
total_casos = CasoDengue.objects.filter(municipio=municipio).count()
print(f"\nTotal de casos no banco: {total_casos}")

# Gerar agregações
print("\nGerando agregações...")
try:
    call_command('gerar_agregacoes', municipio='Mossoró', periodo='DIARIO')
    print("✓ Agregações geradas")
except Exception as e:
    print(f"✗ Erro ao gerar agregações: {e}")

# Verificar agregações
total_agregacoes = AgregacaoCasos.objects.filter(municipio=municipio).count()
print(f"Total de agregações: {total_agregacoes}")

print("\n✓ Teste concluído!")

