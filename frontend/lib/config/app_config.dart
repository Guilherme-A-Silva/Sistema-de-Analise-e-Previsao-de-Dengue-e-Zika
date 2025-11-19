class AppConfig {
  // Configuração da API
  // Altere estas URLs conforme necessário
  static const String apiBaseUrl = 'http://localhost:8000/api';
  static const String mlBaseUrl = 'http://localhost:8000/ml';
  
  // Para dispositivos móveis, use o IP da sua máquina:
  // static const String apiBaseUrl = 'http://192.168.1.100:8000/api';
  // static const String mlBaseUrl = 'http://192.168.1.100:8000/ml';
  
  // Configurações de mapa
  static const double defaultLatitude = -5.1875; // Mossoró
  static const double defaultLongitude = -37.3441;
  static const double defaultZoom = 12.0;
  
  // Configurações de predição
  static const int defaultDiasFuturos = 7;
  static const int defaultSequenceLength = 30;
  static const int defaultEpochs = 100;
  
  // Configurações de hotspots
  static const double defaultRaioKm = 5.0;
  static const int defaultMinCasos = 10;
}

