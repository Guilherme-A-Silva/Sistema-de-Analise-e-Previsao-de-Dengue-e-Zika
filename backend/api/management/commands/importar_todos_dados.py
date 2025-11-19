"""
Comando principal para importar todos os dados disponíveis
Orquestra a importação de múltiplas fontes
"""
from django.core.management.base import BaseCommand
from django.core.management import call_command
import os
import glob


class Command(BaseCommand):
    help = 'Importa todos os dados disponíveis de múltiplas fontes'

    def add_arguments(self, parser):
        parser.add_argument(
            '--diretorio-dados',
            type=str,
            default='dados',
            help='Diretório com arquivos de dados (padrão: dados/)'
        )
        parser.add_argument(
            '--municipios',
            type=str,
            nargs='+',
            help='Lista de municípios para processar (ex: "Mossoró" "Natal")'
        )
        parser.add_argument(
            '--apenas-casos',
            action='store_true',
            help='Importar apenas casos (não importa dados ambientais)'
        )
        parser.add_argument(
            '--apenas-clima',
            action='store_true',
            help='Importar apenas dados climáticos'
        )

    def handle(self, *args, **options):
        diretorio = options['diretorio_dados']
        municipios = options.get('municipios', [])
        
        self.stdout.write(self.style.SUCCESS('=== Iniciando importação completa ===\n'))
        
        # Criar diretório se não existir
        if not os.path.exists(diretorio):
            os.makedirs(diretorio)
            self.stdout.write(
                self.style.WARNING(
                    f'Diretório {diretorio} criado. Coloque seus arquivos de dados lá.'
                )
            )
        
        # 1. Importar casos de dengue/Zika
        if not options['apenas_clima']:
            self.stdout.write('\n--- Importando casos de dengue/Zika ---')
            self.importar_casos(diretorio, municipios)
        
        # 2. Importar dados climáticos
        if not options['apenas_casos']:
            self.stdout.write('\n--- Importando dados climáticos ---')
            self.importar_clima(diretorio, municipios)
        
        # 3. Gerar agregações
        if not options['apenas_clima']:
            self.stdout.write('\n--- Gerando agregações ---')
            self.gerar_agregacoes(municipios)
        
        self.stdout.write(
            self.style.SUCCESS('\n=== Importação completa finalizada! ===')
        )

    def importar_casos(self, diretorio, municipios):
        """Importa casos de arquivos CSV/JSON"""
        # Buscar arquivos de casos
        padroes = [
            f'{diretorio}/**/*casos*.csv',
            f'{diretorio}/**/*dengue*.csv',
            f'{diretorio}/**/*zika*.csv',
            f'{diretorio}/**/*sinan*.csv',
            f'{diretorio}/**/*datasus*.csv',
            f'{diretorio}/**/*casos*.json',
        ]
        
        arquivos = []
        for padrao in padroes:
            arquivos.extend(glob.glob(padrao, recursive=True))
        
        if not arquivos:
            self.stdout.write(
                self.style.WARNING(
                    f'Nenhum arquivo de casos encontrado em {diretorio}/'
                )
            )
            return
        
        for arquivo in arquivos:
            self.stdout.write(f'Processando: {arquivo}')
            
            # Tentar detectar município do nome do arquivo
            municipio_detectado = self.detectar_municipio(arquivo, municipios)
            
            if municipio_detectado:
                try:
                    # Detectar formato
                    formato = 'json' if arquivo.endswith('.json') else 'csv'
                    
                    call_command(
                        'importar_casos',
                        arquivo,
                        municipio=municipio_detectado,
                        estado='RN',
                        formato=formato
                    )
                    self.stdout.write(
                        self.style.SUCCESS(f'✓ {arquivo} importado')
                    )
                except Exception as e:
                    self.stdout.write(
                        self.style.ERROR(f'✗ Erro em {arquivo}: {str(e)}')
                    )
            else:
                self.stdout.write(
                    self.style.WARNING(
                        f'Município não detectado para {arquivo}. '
                        'Use --municipios para especificar.'
                    )
                )

    def importar_clima(self, diretorio, municipios):
        """Importa dados climáticos"""
        padroes = [
            f'{diretorio}/**/*clima*.csv',
            f'{diretorio}/**/*temperatura*.csv',
            f'{diretorio}/**/*inmet*.csv',
            f'{diretorio}/**/*meteorologia*.csv',
        ]
        
        arquivos = []
        for padrao in padroes:
            arquivos.extend(glob.glob(padrao, recursive=True))
        
        if not arquivos:
            self.stdout.write(
                self.style.WARNING(
                    f'Nenhum arquivo climático encontrado em {diretorio}/'
                )
            )
            return
        
        for arquivo in arquivos:
            municipio_detectado = self.detectar_municipio(arquivo, municipios)
            
            if municipio_detectado:
                try:
                    call_command(
                        'importar_variaveis_ambientais',
                        arquivo,
                        municipio=municipio_detectado,
                        estado='RN'
                    )
                    self.stdout.write(
                        self.style.SUCCESS(f'✓ {arquivo} importado')
                    )
                except Exception as e:
                    self.stdout.write(
                        self.style.ERROR(f'✗ Erro em {arquivo}: {str(e)}')
                    )

    def gerar_agregacoes(self, municipios):
        """Gera agregações para municípios"""
        from api.models import Municipio
        
        if municipios:
            municipios_obj = Municipio.objects.filter(nome__in=municipios)
        else:
            municipios_obj = Municipio.objects.all()
        
        for municipio in municipios_obj:
            try:
                call_command('gerar_agregacoes', municipio=municipio.nome, periodo='DIARIO')
                call_command('gerar_agregacoes', municipio=municipio.nome, periodo='SEMANAL')
                call_command('gerar_agregacoes', municipio=municipio.nome, periodo='MENSAL')
                self.stdout.write(
                    self.style.SUCCESS(f'✓ Agregações geradas para {municipio.nome}')
                )
            except Exception as e:
                self.stdout.write(
                    self.style.ERROR(f'✗ Erro em {municipio.nome}: {str(e)}')
                )

    def detectar_municipio(self, arquivo, municipios_lista):
        """Tenta detectar município do nome do arquivo"""
        nome_arquivo = os.path.basename(arquivo).lower()
        
        # Lista de municípios conhecidos
        municipios_conhecidos = {
            'mossoro': 'Mossoró',
            'natal': 'Natal',
            'parnamirim': 'Parnamirim',
            'caico': 'Caicó',
            'araraquara': 'Araraquara',
        }
        
        for key, nome in municipios_conhecidos.items():
            if key in nome_arquivo:
                return nome
        
        # Se municípios foram especificados, usar o primeiro
        if municipios_lista:
            return municipios_lista[0]
        
        return None

