"""
Script para criar dados iniciais de exemplo
Execute: python manage.py shell < scripts/create_initial_data.py
ou: python manage.py runscript create_initial_data
"""
from api.models import Municipio, CasoDengue, AgregacaoCasos
from django.utils import timezone
from datetime import timedelta, date
import random

# Criar municípios de exemplo
municipios_data = [
    {'nome': 'Mossoró', 'estado': 'RN', 'codigo_ibge': '2408003', 'latitude': -5.1875, 'longitude': -37.3441, 'populacao': 300000},
    {'nome': 'Natal', 'estado': 'RN', 'codigo_ibge': '2408102', 'latitude': -5.7945, 'longitude': -35.2110, 'populacao': 884122},
    {'nome': 'Araraquara', 'estado': 'SP', 'codigo_ibge': '3503208', 'latitude': -21.7944, 'longitude': -48.1756, 'populacao': 238339},
]

for m_data in municipios_data:
    municipio, created = Municipio.objects.get_or_create(
        codigo_ibge=m_data['codigo_ibge'],
        defaults=m_data
    )
    if created:
        print(f"Município criado: {municipio.nome}")

# Criar agregações de casos de exemplo (últimos 90 dias)
for municipio in Municipio.objects.all():
    for i in range(90):
        data = date.today() - timedelta(days=90-i)
        
        # Simular casos com variação sazonal
        base_casos = random.randint(5, 30)
        # Aumentar casos em períodos específicos (simulação de surto)
        if i % 30 < 10:  # Simular surto a cada ~30 dias
            base_casos = random.randint(30, 60)
        
        casos_dengue = random.randint(0, int(base_casos * 0.7))
        casos_zika = random.randint(0, int(base_casos * 0.2))
        casos_chikungunya = random.randint(0, int(base_casos * 0.1))
        total = casos_dengue + casos_zika + casos_chikungunya
        
        agregacao, created = AgregacaoCasos.objects.get_or_create(
            municipio=municipio,
            data=data,
            periodo='DIARIO',
            defaults={
                'casos_dengue': casos_dengue,
                'casos_zika': casos_zika,
                'casos_chikungunya': casos_chikungunya,
                'total_casos': total,
            }
        )
        if created:
            print(f"Agregação criada: {municipio.nome} - {data} - {total} casos")

print("\nDados iniciais criados com sucesso!")

