class CasoDengue {
  final int id;
  final int municipioId;
  final String municipioNome;
  final String municipioEstado;
  final DateTime dataNotificacao;
  final DateTime? dataSintomas;
  final String tipoDoenca; // DENGUE, ZIKA, CHIKUNGUNYA
  final String status; // CONFIRMADO, SUSPEITO, DESCARTADO
  final int? idade;
  final String? sexo;
  final double? latitude;
  final double? longitude;
  final String? bairro;
  final String? observacoes;

  CasoDengue({
    required this.id,
    required this.municipioId,
    required this.municipioNome,
    required this.municipioEstado,
    required this.dataNotificacao,
    this.dataSintomas,
    required this.tipoDoenca,
    required this.status,
    this.idade,
    this.sexo,
    this.latitude,
    this.longitude,
    this.bairro,
    this.observacoes,
  });

  factory CasoDengue.fromJson(Map<String, dynamic> json) {
    return CasoDengue(
      id: json['id'],
      municipioId: json['municipio'],
      municipioNome: json['municipio_nome'] ?? '',
      municipioEstado: json['municipio_estado'] ?? '',
      dataNotificacao: DateTime.parse(json['data_notificacao']),
      dataSintomas: json['data_sintomas'] != null 
          ? DateTime.parse(json['data_sintomas']) 
          : null,
      tipoDoenca: json['tipo_doenca'],
      status: json['status'],
      idade: json['idade'],
      sexo: json['sexo'],
      latitude: json['latitude']?.toDouble(),
      longitude: json['longitude']?.toDouble(),
      bairro: json['bairro'],
      observacoes: json['observacoes'],
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'id': id,
      'municipio': municipioId,
      'data_notificacao': dataNotificacao.toIso8601String().split('T')[0],
      'data_sintomas': dataSintomas?.toIso8601String().split('T')[0],
      'tipo_doenca': tipoDoenca,
      'status': status,
      'idade': idade,
      'sexo': sexo,
      'latitude': latitude,
      'longitude': longitude,
      'bairro': bairro,
      'observacoes': observacoes,
    };
  }
}

