"""
Comando para buscar dados meteorológicos do INMET
Nota: Requer acesso à API do INMET ou arquivos já baixados
"""
from django.core.management.base import BaseCommand, CommandError
from api.models import Municipio, VariavelAmbiental
import requests
import pandas as pd
from datetime import datetime, timedelta
import json


class Command(BaseCommand):
    help = 'Busca e importa dados meteorológicos do INMET'

    def add_arguments(self, parser):
        parser.add_argument(
            '--municipio',
            type=str,
            required=True,
            help='Nome do município'
        )
        parser.add_argument(
            '--estado',
            type=str,
            default='RN',
            help='Estado'
        )
        parser.add_argument(
            '--data-inicio',
            type=str,
            help='Data início (YYYY-MM-DD). Se não especificado, usa últimos 30 dias'
        )
        parser.add_argument(
            '--data-fim',
            type=str,
            help='Data fim (YYYY-MM-DD). Se não especificado, usa hoje'
        )
        parser.add_argument(
            '--estacao',
            type=str,
            help='Código da estação meteorológica (opcional)'
        )
        parser.add_argument(
            '--arquivo',
            type=str,
            help='Arquivo CSV já baixado do INMET (alternativa à API)'
        )

    def handle(self, *args, **options):
        municipio_nome = options['municipio']
        estado = options['estado']
        
        try:
            municipio = Municipio.objects.get(nome=municipio_nome, estado=estado)
        except Municipio.DoesNotExist:
            raise CommandError(f'Município {municipio_nome} não encontrado')
        
        if options['arquivo']:
            self.importar_de_arquivo(options['arquivo'], municipio)
        else:
            self.buscar_da_api(options, municipio)
        
        self.stdout.write(self.style.SUCCESS('Dados meteorológicos importados!'))

    def buscar_da_api(self, options, municipio):
        """Busca dados da API do INMET"""
        # Códigos de estação para alguns municípios
        estacoes = {
            'Mossoró': 'A338',
            'Natal': 'A401',
            'Parnamirim': 'A401',
        }
        
        estacao_codigo = options.get('estacao') or estacoes.get(municipio.nome)
        
        if not estacao_codigo:
            self.stdout.write(
                self.style.WARNING(
                    f'Estação não encontrada para {municipio.nome}. '
                    'Use --estacao ou --arquivo para importar dados manuais.'
                )
            )
            return
        
        # Calcular datas
        if options['data_fim']:
            data_fim = datetime.strptime(options['data_fim'], '%Y-%m-%d').date()
        else:
            data_fim = datetime.now().date()
        
        if options['data_inicio']:
            data_inicio = datetime.strptime(options['data_inicio'], '%Y-%m-%d').date()
        else:
            data_inicio = data_fim - timedelta(days=30)
        
        self.stdout.write(
            f'Buscando dados de {data_inicio} a {data_fim} para estação {estacao_codigo}...'
        )
        
        # API do INMET (pode variar, verificar documentação atual)
        # Exemplo de URL (ajustar conforme API atual)
        try:
            url = f'https://apitempo.inmet.gov.br/estacao/{data_inicio}/{data_fim}/{estacao_codigo}'
            response = requests.get(url, timeout=30)
            
            if response.status_code == 200:
                dados = response.json()
                self.processar_dados_api(dados, municipio)
            else:
                self.stdout.write(
                    self.style.WARNING(
                        f'Erro ao buscar da API: {response.status_code}. '
                        'Use --arquivo para importar dados manuais.'
                    )
                )
        except Exception as e:
            self.stdout.write(
                self.style.WARNING(
                    f'Erro ao acessar API: {str(e)}. '
                    'Use --arquivo para importar dados manuais.'
                )
            )

    def importar_de_arquivo(self, arquivo, municipio):
        """Importa dados de arquivo CSV do INMET"""
        try:
            df = pd.read_csv(arquivo, encoding='latin-1', sep=';', low_memory=False)
            
            # Mapear colunas comuns do INMET
            colunas_data = ['DATA', 'DT_MEDICAO', 'Data']
            coluna_data = None
            for col in colunas_data:
                if col in df.columns:
                    coluna_data = col
                    break
            
            if not coluna_data:
                raise CommandError('Coluna de data não encontrada no arquivo')
            
            df[coluna_data] = pd.to_datetime(df[coluna_data], format='%Y-%m-%d', errors='coerce')
            
            # Mapear variáveis
            variaveis = {
                'TEMPERATURA': ['TEM_MAX', 'TEM_INS', 'TEM_MED', 'TEMPERATURA'],
                'UMIDADE': ['UMD_INS', 'UMD_MED', 'UMIDADE', 'UMIDADE_REL'],
                'PRECIPITACAO': ['CHUVA', 'PRECIPITACAO', 'PREC'],
                'VENTO': ['VEN_VEL', 'VENTO', 'VELOCIDADE_VENTO'],
                'PRESSAO': ['PRE_INS', 'PRESSAO', 'PRES'],
            }
            
            criados = 0
            
            for tipo_var, colunas_possiveis in variaveis.items():
                coluna = None
                for col in colunas_possiveis:
                    if col in df.columns:
                        coluna = col
                        break
                
                if coluna:
                    for _, row in df.iterrows():
                        if pd.notna(row[coluna_data]) and pd.notna(row[coluna]):
                            try:
                                VariavelAmbiental.objects.get_or_create(
                                    municipio=municipio,
                                    data=row[coluna_data].date(),
                                    tipo_variavel=tipo_var,
                                    defaults={
                                        'valor': float(row[coluna]),
                                        'unidade': self.get_unidade(tipo_var),
                                        'fonte': 'INMET'
                                    }
                                )
                                criados += 1
                            except:
                                pass
            
            self.stdout.write(
                self.style.SUCCESS(f'{criados} registros meteorológicos criados')
            )
            
        except Exception as e:
            raise CommandError(f'Erro ao processar arquivo: {str(e)}')

    def processar_dados_api(self, dados, municipio):
        """Processa dados da API do INMET"""
        # Implementar conforme estrutura da API
        # Exemplo genérico:
        criados = 0
        for item in dados:
            try:
                data = datetime.strptime(item.get('DT_MEDICAO'), '%Y-%m-%d').date()
                
                # Temperatura
                if item.get('TEM_MAX'):
                    VariavelAmbiental.objects.get_or_create(
                        municipio=municipio,
                        data=data,
                        tipo_variavel='TEMPERATURA',
                        defaults={
                            'valor': float(item['TEM_MAX']),
                            'unidade': '°C',
                            'fonte': 'INMET'
                        }
                    )
                    criados += 1
                
                # Umidade
                if item.get('UMD_MED'):
                    VariavelAmbiental.objects.get_or_create(
                        municipio=municipio,
                        data=data,
                        tipo_variavel='UMIDADE',
                        defaults={
                            'valor': float(item['UMD_MED']),
                            'unidade': '%',
                            'fonte': 'INMET'
                        }
                    )
                    criados += 1
                
                # Precipitação
                if item.get('CHUVA'):
                    VariavelAmbiental.objects.get_or_create(
                        municipio=municipio,
                        data=data,
                        tipo_variavel='PRECIPITACAO',
                        defaults={
                            'valor': float(item['CHUVA']),
                            'unidade': 'mm',
                            'fonte': 'INMET'
                        }
                    )
                    criados += 1
                    
            except Exception as e:
                continue
        
        self.stdout.write(
            self.style.SUCCESS(f'{criados} registros criados')
        )

    def get_unidade(self, tipo_var):
        """Retorna unidade para tipo de variável"""
        unidades = {
            'TEMPERATURA': '°C',
            'UMIDADE': '%',
            'PRECIPITACAO': 'mm',
            'VENTO': 'm/s',
            'PRESSAO': 'hPa',
        }
        return unidades.get(tipo_var, '')

