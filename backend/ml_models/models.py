from django.db import models
from api.models import Municipio


class ModeloML(models.Model):
    """Modelo para armazenar informações sobre modelos de ML treinados"""
    TIPO_MODELO_CHOICES = [
        ('LSTM', 'LSTM (Long Short-Term Memory)'),
        ('ARIMA', 'ARIMA'),
        ('PROPHET', 'Facebook Prophet'),
        ('RANDOM_FOREST', 'Random Forest'),
        ('XGBOOST', 'XGBoost'),
        ('SVM', 'Support Vector Machine'),
    ]
    
    nome = models.CharField(max_length=200)
    tipo_modelo = models.CharField(max_length=50, choices=TIPO_MODELO_CHOICES)
    municipio = models.ForeignKey(Municipio, on_delete=models.CASCADE, null=True, blank=True)
    arquivo_modelo = models.FileField(upload_to='ml_models/', null=True, blank=True)
    precisao = models.FloatField(null=True, blank=True)
    mae = models.FloatField(null=True, blank=True, help_text='Mean Absolute Error')
    mse = models.FloatField(null=True, blank=True, help_text='Mean Squared Error')
    r2_score = models.FloatField(null=True, blank=True)
    parametros = models.JSONField(default=dict, blank=True)
    data_treinamento = models.DateTimeField(auto_now_add=True)
    data_atualizacao = models.DateTimeField(auto_now=True)
    ativo = models.BooleanField(default=True)
    observacoes = models.TextField(null=True, blank=True)
    
    class Meta:
        verbose_name = 'Modelo de ML'
        verbose_name_plural = 'Modelos de ML'
        ordering = ['-data_treinamento']
    
    def __str__(self):
        precisao_str = f"{self.precisao:.2%}" if self.precisao else 'N/A'
        return f"{self.tipo_modelo} - {self.nome} ({precisao_str})"


class Predicao(models.Model):
    """Modelo para armazenar predições realizadas"""
    modelo = models.ForeignKey(ModeloML, on_delete=models.CASCADE, related_name='predicoes')
    municipio = models.ForeignKey(Municipio, on_delete=models.CASCADE)
    data_predicao = models.DateField()
    casos_previstos = models.FloatField()
    intervalo_confianca_min = models.FloatField(null=True, blank=True)
    intervalo_confianca_max = models.FloatField(null=True, blank=True)
    casos_reais = models.IntegerField(null=True, blank=True)
    erro = models.FloatField(null=True, blank=True)
    criado_em = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = 'Predição'
        verbose_name_plural = 'Predições'
        ordering = ['-data_predicao']
        indexes = [
            models.Index(fields=['municipio', 'data_predicao']),
        ]
    
    def __str__(self):
        return f"Predição {self.modelo.tipo_modelo} - {self.municipio.nome} - {self.data_predicao}"

