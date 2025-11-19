"""
Comando para buscar e importar dados do DataSUS
Nota: DataSUS geralmente requer download manual, mas este script ajuda a processar os arquivos baixados
"""
from django.core.management.base import BaseCommand, CommandError
from api.models import Municipio, CasoDengue
import pandas as pd
import os
from datetime import datetime


class Command(BaseCommand):
    help = 'Processa e importa dados do DataSUS (arquivos DBC ou CSV já baixados)'

    def add_arguments(self, parser):
        parser.add_argument('arquivo', type=str, help='Caminho do arquivo do DataSUS')
        parser.add_argument(
            '--formato',
            type=str,
            choices=['dbc', 'csv', 'parquet'],
            default='csv',
            help='Formato do arquivo'
        )
        parser.add_argument(
            '--encoding',
            type=str,
            default='latin-1',
            help='Encoding (padrão: latin-1 para DataSUS)'
        )
        parser.add_argument(
            '--delimiter',
            type=str,
            default=';',
            help='Delimitador (padrão: ; para DataSUS)'
        )

    def handle(self, *args, **options):
        arquivo = options['arquivo']
        formato = options['formato']
        
        if not os.path.exists(arquivo):
            raise CommandError(f'Arquivo não encontrado: {arquivo}')
        
        try:
            if formato == 'dbc':
                df = self.ler_dbc(arquivo)
            else:
                df = self.ler_csv(arquivo, options)
            
            self.processar_dados_datasus(df)
            
            self.stdout.write(
                self.style.SUCCESS('Dados do DataSUS importados com sucesso!')
            )
        except Exception as e:
            raise CommandError(f'Erro ao processar: {str(e)}')

    def ler_dbc(self, arquivo):
        """Lê arquivo DBC do DataSUS (requer pyreadstat ou dbfread)"""
        try:
            import pyreadstat
            df, meta = pyreadstat.read_dbc(arquivo, encoding='latin-1')
            return df
        except ImportError:
            raise CommandError(
                'Para ler arquivos DBC, instale: pip install pyreadstat'
            )

    def ler_csv(self, arquivo, options):
        """Lê arquivo CSV do DataSUS"""
        encoding = options['encoding']
        delimiter = options['delimiter']
        
        # Tentar diferentes encodings
        for enc in [encoding, 'latin-1', 'iso-8859-1', 'cp1252', 'utf-8']:
            try:
                df = pd.read_csv(arquivo, encoding=enc, sep=delimiter, low_memory=False)
                self.stdout.write(f'Arquivo lido com encoding: {enc}')
                return df
            except:
                continue
        
        raise CommandError('Não foi possível ler o arquivo com nenhum encoding')

    def processar_dados_datasus(self, df):
        """Processa e importa dados do DataSUS"""
        # Mapear colunas comuns do DataSUS
        mapeamento_colunas = {
            'DT_NOTIFIC': 'data_notificacao',
            'DT_SIN_PRI': 'data_sintomas',
            'ID_MUNICIP': 'codigo_ibge',
            'SG_UF_NOT': 'estado',
            'NU_IDADE_N': 'idade',
            'CS_SEXO': 'sexo',
            'CS_GESTANT': 'gestante',
            'CLASSI_FIN': 'classificacao',
            'CRITERIO': 'criterio',
            'TP_NOT': 'tipo_notificacao',
            'DT_DIGITA': 'data_digitacao',
            'SEM_NOT': 'semana_notificacao',
            'SEM_PRI': 'semana_sintomas',
            'ID_REGIONA': 'regiao',
            'ID_MN_RESI': 'municipio_residencia',
            'ID_OCUPA_N': 'ocupacao',
            'CO_UNI_NOT': 'unidade_notificacao',
        }
        
        # Renomear colunas
        df = df.rename(columns=mapeamento_colunas)
        
        # Normalizar dados
        df['sexo'] = df.get('sexo', pd.Series()).map({'M': 'M', 'F': 'F', 'I': None})
        df['idade'] = pd.to_numeric(df.get('idade', pd.Series()), errors='coerce')
        
        # Processar datas
        df['data_notificacao'] = pd.to_datetime(
            df.get('data_notificacao', pd.Series()),
            format='%d/%m/%Y',
            errors='coerce'
        )
        df['data_sintomas'] = pd.to_datetime(
            df.get('data_sintomas', pd.Series()),
            format='%d/%m/%Y',
            errors='coerce'
        )
        
        # Determinar tipo de doença (pode variar conforme o dataset)
        # Assumindo que é dataset de dengue por padrão
        df['tipo_doenca'] = 'DENGUE'
        
        # Determinar status
        df['status'] = df.get('classificacao', pd.Series()).apply(
            lambda x: self.normalizar_classificacao_datasus(x)
        )
        
        # Agrupar por município e importar
        municipios_processados = {}
        casos_criados = 0
        casos_erro = 0
        
        for _, row in df.iterrows():
            try:
                # Obter ou criar município
                codigo_ibge = str(row.get('codigo_ibge', ''))[:6]  # Primeiros 6 dígitos
                estado = row.get('estado', 'RN')
                
                if codigo_ibge and codigo_ibge not in municipios_processados:
                    municipio, _ = Municipio.objects.get_or_create(
                        codigo_ibge=codigo_ibge,
                        defaults={
                            'nome': self.buscar_nome_municipio(codigo_ibge),
                            'estado': estado
                        }
                    )
                    municipios_processados[codigo_ibge] = municipio
                
                municipio = municipios_processados.get(codigo_ibge)
                if not municipio:
                    casos_erro += 1
                    continue
                
                # Criar caso
                if pd.notna(row.get('data_notificacao')):
                    CasoDengue.objects.get_or_create(
                        municipio=municipio,
                        data_notificacao=row['data_notificacao'].date(),
                        defaults={
                            'data_sintomas': row['data_sintomas'].date() if pd.notna(row.get('data_sintomas')) else None,
                            'tipo_doenca': row.get('tipo_doenca', 'DENGUE'),
                            'status': row.get('status', 'CONFIRMADO'),
                            'idade': int(row['idade']) if pd.notna(row.get('idade')) else None,
                            'sexo': row.get('sexo'),
                        }
                    )
                    casos_criados += 1
                else:
                    casos_erro += 1
                    
            except Exception as e:
                casos_erro += 1
                if casos_erro <= 10:  # Mostrar apenas primeiros 10 erros
                    self.stdout.write(
                        self.style.WARNING(f'Erro ao processar linha: {str(e)}')
                    )
        
        self.stdout.write(
            self.style.SUCCESS(
                f'Casos criados: {casos_criados}, Erros: {casos_erro}'
            )
        )

    def normalizar_classificacao_datasus(self, valor):
        """Normaliza classificação do DataSUS"""
        if pd.isna(valor):
            return 'CONFIRMADO'
        
        valor = str(int(valor)) if isinstance(valor, (int, float)) else str(valor)
        
        # Códigos comuns do DataSUS
        codigos_confirmado = ['1', '2', '3', '5']
        codigos_descartado = ['4', '6']
        
        if valor in codigos_confirmado:
            return 'CONFIRMADO'
        elif valor in codigos_descartado:
            return 'DESCARTADO'
        else:
            return 'SUSPEITO'

    def buscar_nome_municipio(self, codigo_ibge):
        """Busca nome do município pelo código IBGE"""
        # Tabela básica de municípios do RN
        municipios_rn = {
            '240800': 'Mossoró',
            '240810': 'Natal',
            '240325': 'Parnamirim',
            '240120': 'Caicó',
            '240200': 'Currais Novos',
        }
        
        return municipios_rn.get(codigo_ibge[:6], f'Município {codigo_ibge}')

