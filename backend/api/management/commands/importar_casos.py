"""
Comando Django para importar casos de dengue/Zika de arquivos CSV ou JSON
Uso: python manage.py importar_casos arquivo.csv --formato csv
     python manage.py importar_casos arquivo.json --formato json
"""
from django.core.management.base import BaseCommand, CommandError
from api.models import Municipio, CasoDengue
import csv
import json
from datetime import datetime
from django.utils.dateparse import parse_date


class Command(BaseCommand):
    help = 'Importa casos de dengue/Zika de arquivos CSV ou JSON'

    def add_arguments(self, parser):
        parser.add_argument('arquivo', type=str, help='Caminho do arquivo a importar')
        parser.add_argument(
            '--formato',
            type=str,
            choices=['csv', 'json'],
            default='csv',
            help='Formato do arquivo (csv ou json)'
        )
        parser.add_argument(
            '--municipio',
            type=str,
            help='Nome do município (será criado se não existir)'
        )
        parser.add_argument(
            '--estado',
            type=str,
            default='RN',
            help='Estado do município (padrão: RN)'
        )
        parser.add_argument(
            '--delimiter',
            type=str,
            default=',',
            help='Delimitador do CSV (padrão: ,)'
        )
        parser.add_argument(
            '--encoding',
            type=str,
            default='utf-8',
            help='Encoding do arquivo (padrão: utf-8)'
        )

    def handle(self, *args, **options):
        arquivo = options['arquivo']
        formato = options['formato']
        municipio_nome = options['municipio']
        estado = options['estado']
        
        try:
            if formato == 'csv':
                self.importar_csv(arquivo, municipio_nome, estado, options)
            else:
                self.importar_json(arquivo, municipio_nome, estado)
            
            self.stdout.write(
                self.style.SUCCESS(f'Importação concluída com sucesso!')
            )
        except Exception as e:
            raise CommandError(f'Erro ao importar: {str(e)}')

    def importar_csv(self, arquivo, municipio_nome, estado, options):
        """Importa casos de um arquivo CSV"""
        delimiter = options['delimiter']
        encoding = options['encoding']
        
        with open(arquivo, 'r', encoding=encoding) as f:
            reader = csv.DictReader(f, delimiter=delimiter)
            
            municipio = None
            casos_criados = 0
            casos_erro = 0
            
            for row in reader:
                try:
                    # Obter ou criar município
                    if not municipio:
                        if municipio_nome:
                            municipio, _ = Municipio.objects.get_or_create(
                                nome=municipio_nome,
                                estado=estado,
                                defaults={'codigo_ibge': row.get('codigo_ibge')}
                            )
                        elif 'municipio' in row:
                            municipio, _ = Municipio.objects.get_or_create(
                                nome=row['municipio'],
                                estado=row.get('estado', estado),
                                defaults={'codigo_ibge': row.get('codigo_ibge')}
                            )
                        else:
                            raise ValueError('Município não especificado e não encontrado no CSV')
                    
                    # Parsear data
                    data_notificacao = self.parsear_data(
                        row.get('data_notificacao') or 
                        row.get('data') or 
                        row.get('dt_notificacao')
                    )
                    
                    if not data_notificacao:
                        casos_erro += 1
                        continue
                    
                    # Criar caso
                    caso = CasoDengue.objects.create(
                        municipio=municipio,
                        data_notificacao=data_notificacao,
                        data_sintomas=self.parsear_data(row.get('data_sintomas')),
                        tipo_doenca=self.normalizar_tipo_doenca(
                            row.get('tipo_doenca') or 
                            row.get('doenca') or 
                            'DENGUE'
                        ),
                        status=self.normalizar_status(
                            row.get('status') or 
                            row.get('classificacao') or 
                            'CONFIRMADO'
                        ),
                        idade=self.parsear_int(row.get('idade')),
                        sexo=row.get('sexo', '').upper()[:1] if row.get('sexo') else None,
                        latitude=self.parsear_float(row.get('latitude')),
                        longitude=self.parsear_float(row.get('longitude')),
                        bairro=row.get('bairro'),
                        observacoes=row.get('observacoes'),
                    )
                    
                    casos_criados += 1
                    
                except Exception as e:
                    casos_erro += 1
                    self.stdout.write(
                        self.style.WARNING(f'Erro ao processar linha: {str(e)}')
                    )
            
            self.stdout.write(
                self.style.SUCCESS(
                    f'Casos criados: {casos_criados}, Erros: {casos_erro}'
                )
            )

    def importar_json(self, arquivo, municipio_nome, estado):
        """Importa casos de um arquivo JSON"""
        with open(arquivo, 'r', encoding='utf-8') as f:
            data = json.load(f)
            
            # Suporta tanto lista quanto objeto com lista
            if isinstance(data, dict):
                casos_data = data.get('casos', data.get('data', []))
            else:
                casos_data = data
            
            municipio = None
            casos_criados = 0
            casos_erro = 0
            
            for item in casos_data:
                try:
                    # Obter ou criar município
                    if not municipio:
                        nome_municipio = (
                            municipio_nome or 
                            item.get('municipio') or 
                            item.get('municipio_nome')
                        )
                        if nome_municipio:
                            municipio, _ = Municipio.objects.get_or_create(
                                nome=nome_municipio,
                                estado=item.get('estado', estado),
                                defaults={'codigo_ibge': item.get('codigo_ibge')}
                            )
                        else:
                            raise ValueError('Município não especificado')
                    
                    # Parsear data
                    data_notificacao = self.parsear_data(
                        item.get('data_notificacao') or 
                        item.get('data') or 
                        item.get('dt_notificacao')
                    )
                    
                    if not data_notificacao:
                        casos_erro += 1
                        continue
                    
                    # Criar caso
                    caso = CasoDengue.objects.create(
                        municipio=municipio,
                        data_notificacao=data_notificacao,
                        data_sintomas=self.parsear_data(item.get('data_sintomas')),
                        tipo_doenca=self.normalizar_tipo_doenca(
                            item.get('tipo_doenca') or 
                            item.get('doenca') or 
                            'DENGUE'
                        ),
                        status=self.normalizar_status(
                            item.get('status') or 
                            item.get('classificacao') or 
                            'CONFIRMADO'
                        ),
                        idade=self.parsear_int(item.get('idade')),
                        sexo=item.get('sexo', '').upper()[:1] if item.get('sexo') else None,
                        latitude=self.parsear_float(item.get('latitude')),
                        longitude=self.parsear_float(item.get('longitude')),
                        bairro=item.get('bairro'),
                        observacoes=item.get('observacoes'),
                    )
                    
                    casos_criados += 1
                    
                except Exception as e:
                    casos_erro += 1
                    self.stdout.write(
                        self.style.WARNING(f'Erro ao processar item: {str(e)}')
                    )
            
            self.stdout.write(
                self.style.SUCCESS(
                    f'Casos criados: {casos_criados}, Erros: {casos_erro}'
                )
            )

    def parsear_data(self, valor):
        """Parseia uma data de vários formatos"""
        if not valor:
            return None
        
        if isinstance(valor, str):
            # Tentar vários formatos
            formatos = [
                '%Y-%m-%d',
                '%d/%m/%Y',
                '%d-%m-%Y',
                '%Y/%m/%d',
            ]
            
            for formato in formatos:
                try:
                    return datetime.strptime(valor, formato).date()
                except:
                    continue
            
            # Tentar parse_date do Django
            try:
                return parse_date(valor)
            except:
                pass
        
        return None

    def parsear_int(self, valor):
        """Parseia um inteiro"""
        if not valor:
            return None
        try:
            return int(float(str(valor)))
        except:
            return None

    def parsear_float(self, valor):
        """Parseia um float"""
        if not valor:
            return None
        try:
            return float(str(valor))
        except:
            return None

    def normalizar_tipo_doenca(self, valor):
        """Normaliza o tipo de doença"""
        if not valor:
            return 'DENGUE'
        
        valor = str(valor).upper()
        
        if 'DENGUE' in valor:
            return 'DENGUE'
        elif 'ZIKA' in valor:
            return 'ZIKA'
        elif 'CHIKUNGUNYA' in valor or 'CHIK' in valor:
            return 'CHIKUNGUNYA'
        else:
            return 'DENGUE'

    def normalizar_status(self, valor):
        """Normaliza o status do caso"""
        if not valor:
            return 'CONFIRMADO'
        
        valor = str(valor).upper()
        
        if 'CONFIRMADO' in valor or 'CONFIRM' in valor:
            return 'CONFIRMADO'
        elif 'SUSPEITO' in valor or 'SUSPECT' in valor:
            return 'SUSPEITO'
        elif 'DESCARTADO' in valor or 'DISCARD' in valor:
            return 'DESCARTADO'
        else:
            return 'CONFIRMADO'

