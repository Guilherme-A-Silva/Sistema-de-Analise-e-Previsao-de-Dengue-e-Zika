from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator

# PostGIS é opcional - comentado por padrão
# Para usar PostGIS, descomente abaixo, instale GDAL e configure PostGIS no banco
# from django.contrib.gis.db import models as gis_models


class Municipio(models.Model):
    """Modelo para representar municípios"""
    nome = models.CharField(max_length=200)
    estado = models.CharField(max_length=2, default='RN')
    codigo_ibge = models.CharField(max_length=10, unique=True, null=True, blank=True)
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)
    populacao = models.IntegerField(null=True, blank=True)
    
    class Meta:
        verbose_name = 'Município'
        verbose_name_plural = 'Municípios'
        ordering = ['nome']
    
    def __str__(self):
        return f"{self.nome} - {self.estado}"


class CasoDengue(models.Model):
    """Modelo para casos de dengue e Zika"""
    TIPO_DOENCA_CHOICES = [
        ('DENGUE', 'Dengue'),
        ('ZIKA', 'Zika'),
        ('CHIKUNGUNYA', 'Chikungunya'),
    ]
    
    STATUS_CHOICES = [
        ('CONFIRMADO', 'Confirmado'),
        ('SUSPEITO', 'Suspeito'),
        ('DESCARTADO', 'Descartado'),
    ]
    
    municipio = models.ForeignKey(Municipio, on_delete=models.CASCADE, related_name='casos_dengue')
    data_notificacao = models.DateField()
    data_sintomas = models.DateField(null=True, blank=True)
    tipo_doenca = models.CharField(max_length=20, choices=TIPO_DOENCA_CHOICES, default='DENGUE')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='CONFIRMADO')
    idade = models.IntegerField(null=True, blank=True, validators=[MinValueValidator(0), MaxValueValidator(150)])
    sexo = models.CharField(max_length=1, choices=[('M', 'Masculino'), ('F', 'Feminino')], null=True, blank=True)
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)
    # PostGIS opcional - descomente se usar PostGIS
    # localizacao = gis_models.PointField(null=True, blank=True, srid=4326)
    bairro = models.CharField(max_length=200, null=True, blank=True)
    observacoes = models.TextField(null=True, blank=True)
    criado_em = models.DateTimeField(auto_now_add=True)
    atualizado_em = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Caso de Dengue/Zika'
        verbose_name_plural = 'Casos de Dengue/Zika'
        ordering = ['-data_notificacao']
        indexes = [
            models.Index(fields=['data_notificacao', 'municipio']),
            models.Index(fields=['tipo_doenca', 'status']),
        ]
    
    def __str__(self):
        return f"{self.tipo_doenca} - {self.municipio.nome} - {self.data_notificacao}"


class VariavelAmbiental(models.Model):
    """Modelo para variáveis ambientais (temperatura, umidade, etc)"""
    TIPO_VARIAVEL_CHOICES = [
        ('TEMPERATURA', 'Temperatura'),
        ('UMIDADE', 'Umidade'),
        ('PRECIPITACAO', 'Precipitação'),
        ('VENTO', 'Velocidade do Vento'),
        ('PRESSAO', 'Pressão Atmosférica'),
    ]
    
    municipio = models.ForeignKey(Municipio, on_delete=models.CASCADE, related_name='variaveis_ambientais')
    data = models.DateField()
    tipo_variavel = models.CharField(max_length=20, choices=TIPO_VARIAVEL_CHOICES)
    valor = models.FloatField()
    unidade = models.CharField(max_length=20, default='°C')
    fonte = models.CharField(max_length=200, null=True, blank=True)
    criado_em = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = 'Variável Ambiental'
        verbose_name_plural = 'Variáveis Ambientais'
        ordering = ['-data', 'municipio']
        unique_together = ['municipio', 'data', 'tipo_variavel']
        indexes = [
            models.Index(fields=['data', 'municipio', 'tipo_variavel']),
        ]
    
    def __str__(self):
        return f"{self.tipo_variavel} - {self.municipio.nome} - {self.data}"


class VariavelSocioeconomica(models.Model):
    """Modelo para variáveis socioeconômicas"""
    TIPO_VARIAVEL_CHOICES = [
        ('RENDA_MEDIA', 'Renda Média'),
        ('IDH', 'Índice de Desenvolvimento Humano'),
        ('ACESSO_SAUDE', 'Acesso à Saúde'),
        ('ESCOLARIDADE', 'Escolaridade Média'),
        ('DENSIDADE_DEMOGRAFICA', 'Densidade Demográfica'),
        ('COBERTURA_ESGOTO', 'Cobertura de Esgoto'),
        ('COBERTURA_AGUA', 'Cobertura de Água'),
    ]
    
    municipio = models.ForeignKey(Municipio, on_delete=models.CASCADE, related_name='variaveis_socioeconomicas')
    ano = models.IntegerField()
    tipo_variavel = models.CharField(max_length=30, choices=TIPO_VARIAVEL_CHOICES)
    valor = models.FloatField()
    fonte = models.CharField(max_length=200, null=True, blank=True)
    criado_em = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = 'Variável Socioeconômica'
        verbose_name_plural = 'Variáveis Socioeconômicas'
        ordering = ['-ano', 'municipio']
        unique_together = ['municipio', 'ano', 'tipo_variavel']
        indexes = [
            models.Index(fields=['ano', 'municipio', 'tipo_variavel']),
        ]
    
    def __str__(self):
        return f"{self.tipo_variavel} - {self.municipio.nome} - {self.ano}"


class DadosLimpezaPublica(models.Model):
    """Modelo para dados de limpeza de locais públicos"""
    municipio = models.ForeignKey(Municipio, on_delete=models.CASCADE, related_name='dados_limpeza')
    data = models.DateField()
    quantidade_locais_limpos = models.IntegerField(default=0)
    quantidade_imoveis_abandonados = models.IntegerField(default=0)
    quantidade_focos_eliminados = models.IntegerField(default=0)
    observacoes = models.TextField(null=True, blank=True)
    criado_em = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = 'Dados de Limpeza Pública'
        verbose_name_plural = 'Dados de Limpeza Pública'
        ordering = ['-data', 'municipio']
        unique_together = ['municipio', 'data']
    
    def __str__(self):
        return f"Limpeza - {self.municipio.nome} - {self.data}"


class AgregacaoCasos(models.Model):
    """Modelo para agregações diárias/semanais/mensais de casos"""
    municipio = models.ForeignKey(Municipio, on_delete=models.CASCADE, related_name='agregacoes_casos')
    data = models.DateField()
    periodo = models.CharField(max_length=20, choices=[
        ('DIARIO', 'Diário'),
        ('SEMANAL', 'Semanal'),
        ('MENSAL', 'Mensal'),
    ], default='DIARIO')
    casos_dengue = models.IntegerField(default=0)
    casos_zika = models.IntegerField(default=0)
    casos_chikungunya = models.IntegerField(default=0)
    total_casos = models.IntegerField(default=0)
    criado_em = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = 'Agregação de Casos'
        verbose_name_plural = 'Agregações de Casos'
        ordering = ['-data', 'municipio']
        unique_together = ['municipio', 'data', 'periodo']
        indexes = [
            models.Index(fields=['data', 'municipio', 'periodo']),
        ]
    
    def __str__(self):
        return f"Agregação - {self.municipio.nome} - {self.data} ({self.periodo})"

