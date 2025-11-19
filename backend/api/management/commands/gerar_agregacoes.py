"""
Comando para gerar agregações de casos (diárias, semanais, mensais)
a partir dos casos individuais já importados
Uso: python manage.py gerar_agregacoes --municipio "Mossoró" --periodo DIARIO
"""
from django.core.management.base import BaseCommand
from api.models import Municipio, CasoDengue, AgregacaoCasos
from django.db.models import Count, Q
from datetime import timedelta


class Command(BaseCommand):
    help = 'Gera agregações de casos a partir dos casos individuais'

    def add_arguments(self, parser):
        parser.add_argument(
            '--municipio',
            type=str,
            help='Nome do município (opcional, se não especificado processa todos)'
        )
        parser.add_argument(
            '--periodo',
            type=str,
            choices=['DIARIO', 'SEMANAL', 'MENSAL'],
            default='DIARIO',
            help='Período de agregação'
        )
        parser.add_argument(
            '--recriar',
            action='store_true',
            help='Recriar agregações existentes'
        )

    def handle(self, *args, **options):
        municipio_nome = options['municipio']
        periodo = options['periodo']
        recriar = options['recriar']
        
        if municipio_nome:
            municipios = Municipio.objects.filter(nome=municipio_nome)
        else:
            municipios = Municipio.objects.all()
        
        total_agregacoes = 0
        
        for municipio in municipios:
            self.stdout.write(f'Processando {municipio.nome}...')
            
            if recriar:
                AgregacaoCasos.objects.filter(municipio=municipio, periodo=periodo).delete()
            
            casos = CasoDengue.objects.filter(
                municipio=municipio,
                status='CONFIRMADO'
            ).order_by('data_notificacao')
            
            if not casos.exists():
                self.stdout.write(
                    self.style.WARNING(f'Sem casos para {municipio.nome}')
                )
                continue
            
            # Agrupar por data
            if periodo == 'DIARIO':
                agregacoes = self.agregar_diario(casos, municipio)
            elif periodo == 'SEMANAL':
                agregacoes = self.agregar_semanal(casos, municipio)
            else:
                agregacoes = self.agregar_mensal(casos, municipio)
            
            total_agregacoes += agregacoes
        
        self.stdout.write(
            self.style.SUCCESS(
                f'Total de {total_agregacoes} agregações criadas/atualizadas'
            )
        )

    def agregar_diario(self, casos, municipio):
        """Agrega casos por dia"""
        criadas = 0
        datas_processadas = set()
        
        for caso in casos:
            data = caso.data_notificacao
            
            if data in datas_processadas:
                continue
            
            agregacao, created = AgregacaoCasos.objects.get_or_create(
                municipio=municipio,
                data=data,
                periodo='DIARIO',
                defaults={}
            )
            
            # Recalcular contagens
            casos_dia = casos.filter(data_notificacao=data)
            agregacao.casos_dengue = casos_dia.filter(tipo_doenca='DENGUE').count()
            agregacao.casos_zika = casos_dia.filter(tipo_doenca='ZIKA').count()
            agregacao.casos_chikungunya = casos_dia.filter(tipo_doenca='CHIKUNGUNYA').count()
            agregacao.total_casos = casos_dia.count()
            agregacao.save()
            
            datas_processadas.add(data)
            criadas += 1
        
        return criadas

    def agregar_semanal(self, casos, municipio):
        """Agrega casos por semana"""
        criadas = 0
        semanas_processadas = set()
        
        for caso in casos:
            # Calcular início da semana (segunda-feira)
            data = caso.data_notificacao
            dias_semana = data.weekday()
            inicio_semana = data - timedelta(days=dias_semana)
            
            if inicio_semana in semanas_processadas:
                continue
            
            agregacao, created = AgregacaoCasos.objects.get_or_create(
                municipio=municipio,
                data=inicio_semana,
                periodo='SEMANAL',
                defaults={}
            )
            
            # Casos da semana
            fim_semana = inicio_semana + timedelta(days=6)
            casos_semana = casos.filter(
                data_notificacao__gte=inicio_semana,
                data_notificacao__lte=fim_semana
            )
            
            agregacao.casos_dengue = casos_semana.filter(tipo_doenca='DENGUE').count()
            agregacao.casos_zika = casos_semana.filter(tipo_doenca='ZIKA').count()
            agregacao.casos_chikungunya = casos_semana.filter(tipo_doenca='CHIKUNGUNYA').count()
            agregacao.total_casos = casos_semana.count()
            agregacao.save()
            
            semanas_processadas.add(inicio_semana)
            criadas += 1
        
        return criadas

    def agregar_mensal(self, casos, municipio):
        """Agrega casos por mês"""
        criadas = 0
        meses_processados = set()
        
        for caso in casos:
            data = caso.data_notificacao
            inicio_mes = data.replace(day=1)
            
            if inicio_mes in meses_processados:
                continue
            
            agregacao, created = AgregacaoCasos.objects.get_or_create(
                municipio=municipio,
                data=inicio_mes,
                periodo='MENSAL',
                defaults={}
            )
            
            # Casos do mês
            if inicio_mes.month == 12:
                fim_mes = inicio_mes.replace(year=inicio_mes.year + 1, month=1)
            else:
                fim_mes = inicio_mes.replace(month=inicio_mes.month + 1)
            
            casos_mes = casos.filter(
                data_notificacao__gte=inicio_mes,
                data_notificacao__lt=fim_mes
            )
            
            agregacao.casos_dengue = casos_mes.filter(tipo_doenca='DENGUE').count()
            agregacao.casos_zika = casos_mes.filter(tipo_doenca='ZIKA').count()
            agregacao.casos_chikungunya = casos_mes.filter(tipo_doenca='CHIKUNGUNYA').count()
            agregacao.total_casos = casos_mes.count()
            agregacao.save()
            
            meses_processados.add(inicio_mes)
            criadas += 1
        
        return criadas

