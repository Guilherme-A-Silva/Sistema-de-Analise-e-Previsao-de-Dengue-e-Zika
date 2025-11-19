"""
Comando para importar variáveis ambientais (temperatura, umidade, etc)
Uso: python manage.py importar_variaveis_ambientais arquivo.csv --municipio "Mossoró"
"""
from django.core.management.base import BaseCommand, CommandError
from api.models import Municipio, VariavelAmbiental
import csv
import json
from datetime import datetime
from django.utils.dateparse import parse_date


class Command(BaseCommand):
    help = 'Importa variáveis ambientais de arquivos CSV ou JSON'

    def add_arguments(self, parser):
        parser.add_argument('arquivo', type=str, help='Caminho do arquivo')
        parser.add_argument('--formato', type=str, choices=['csv', 'json'], default='csv')
        parser.add_argument('--municipio', type=str, required=True, help='Nome do município')
        parser.add_argument('--estado', type=str, default='RN')

    def handle(self, *args, **options):
        arquivo = options['arquivo']
        formato = options['formato']
        municipio_nome = options['municipio']
        estado = options['estado']
        
        try:
            municipio = Municipio.objects.get(nome=municipio_nome, estado=estado)
        except Municipio.DoesNotExist:
            raise CommandError(f'Município {municipio_nome} não encontrado')
        
        if formato == 'csv':
            self.importar_csv(arquivo, municipio)
        else:
            self.importar_json(arquivo, municipio)
        
        self.stdout.write(self.style.SUCCESS('Importação concluída!'))

    def importar_csv(self, arquivo, municipio):
        with open(arquivo, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            criados = 0
            
            for row in reader:
                try:
                    data = self.parsear_data(row.get('data') or row.get('date'))
                    tipo = self.normalizar_tipo(row.get('tipo') or row.get('tipo_variavel'))
                    valor = float(row.get('valor') or row.get('value'))
                    unidade = row.get('unidade', '°C')
                    
                    VariavelAmbiental.objects.get_or_create(
                        municipio=municipio,
                        data=data,
                        tipo_variavel=tipo,
                        defaults={'valor': valor, 'unidade': unidade}
                    )
                    criados += 1
                except Exception as e:
                    self.stdout.write(self.style.WARNING(f'Erro: {str(e)}'))
            
            self.stdout.write(self.style.SUCCESS(f'{criados} registros criados'))

    def importar_json(self, arquivo, municipio):
        with open(arquivo, 'r', encoding='utf-8') as f:
            data = json.load(f)
            if isinstance(data, dict):
                items = data.get('dados', data.get('variaveis', []))
            else:
                items = data
            
            criados = 0
            for item in items:
                try:
                    data = self.parsear_data(item.get('data'))
                    tipo = self.normalizar_tipo(item.get('tipo_variavel'))
                    valor = float(item.get('valor'))
                    
                    VariavelAmbiental.objects.get_or_create(
                        municipio=municipio,
                        data=data,
                        tipo_variavel=tipo,
                        defaults={'valor': valor, 'unidade': item.get('unidade', '°C')}
                    )
                    criados += 1
                except Exception as e:
                    self.stdout.write(self.style.WARNING(f'Erro: {str(e)}'))
            
            self.stdout.write(self.style.SUCCESS(f'{criados} registros criados'))

    def parsear_data(self, valor):
        if not valor:
            return None
        if isinstance(valor, str):
            formatos = ['%Y-%m-%d', '%d/%m/%Y', '%d-%m-%Y']
            for fmt in formatos:
                try:
                    return datetime.strptime(valor, fmt).date()
                except:
                    continue
            try:
                return parse_date(valor)
            except:
                pass
        return None

    def normalizar_tipo(self, valor):
        valor = str(valor).upper()
        tipos = {
            'TEMPERATURA': 'TEMPERATURA',
            'TEMP': 'TEMPERATURA',
            'UMIDADE': 'UMIDADE',
            'HUMIDITY': 'UMIDADE',
            'PRECIPITACAO': 'PRECIPITACAO',
            'PRECIPITACAO': 'PRECIPITACAO',
            'RAIN': 'PRECIPITACAO',
            'VENTO': 'VENTO',
            'WIND': 'VENTO',
            'PRESSAO': 'PRESSAO',
            'PRESSURE': 'PRESSAO',
        }
        return tipos.get(valor, 'TEMPERATURA')

