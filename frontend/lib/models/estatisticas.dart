class EstatisticasCasos {
  final String municipio;
  final int totalCasos;
  final int casosDengue;
  final int casosZika;
  final int casosChikungunya;
  final DateTime? periodoInicio;
  final DateTime? periodoFim;
  final double taxaIncidencia;

  EstatisticasCasos({
    required this.municipio,
    required this.totalCasos,
    required this.casosDengue,
    required this.casosZika,
    required this.casosChikungunya,
    this.periodoInicio,
    this.periodoFim,
    required this.taxaIncidencia,
  });

  factory EstatisticasCasos.fromJson(Map<String, dynamic> json) {
    return EstatisticasCasos(
      municipio: json['municipio'],
      totalCasos: json['total_casos'],
      casosDengue: json['casos_dengue'],
      casosZika: json['casos_zika'],
      casosChikungunya: json['casos_chikungunya'],
      periodoInicio: json['periodo_inicio'] != null 
          ? DateTime.parse(json['periodo_inicio']) 
          : null,
      periodoFim: json['periodo_fim'] != null 
          ? DateTime.parse(json['periodo_fim']) 
          : null,
      taxaIncidencia: json['taxa_incidencia']?.toDouble() ?? 0.0,
    );
  }
}

class Hotspot {
  final String bairro;
  final String municipio;
  final int totalCasos;
  final double latitude;
  final double longitude;
  final double raioKm;

  Hotspot({
    required this.bairro,
    required this.municipio,
    required this.totalCasos,
    required this.latitude,
    required this.longitude,
    required this.raioKm,
  });

  factory Hotspot.fromJson(Map<String, dynamic> json) {
    return Hotspot(
      bairro: json['bairro'],
      municipio: json['municipio'],
      totalCasos: json['total_casos'],
      latitude: json['latitude']?.toDouble(),
      longitude: json['longitude']?.toDouble(),
      raioKm: json['raio_km']?.toDouble() ?? 5.0,
    );
  }
}

