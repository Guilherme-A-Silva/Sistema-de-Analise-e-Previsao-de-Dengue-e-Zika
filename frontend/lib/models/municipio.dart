class Municipio {
  final int id;
  final String nome;
  final String estado;
  final String? codigoIbge;
  final double? latitude;
  final double? longitude;
  final int? populacao;

  Municipio({
    required this.id,
    required this.nome,
    required this.estado,
    this.codigoIbge,
    this.latitude,
    this.longitude,
    this.populacao,
  });

  factory Municipio.fromJson(Map<String, dynamic> json) {
    return Municipio(
      id: json['id'],
      nome: json['nome'],
      estado: json['estado'],
      codigoIbge: json['codigo_ibge'],
      latitude: json['latitude']?.toDouble(),
      longitude: json['longitude']?.toDouble(),
      populacao: json['populacao'],
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'id': id,
      'nome': nome,
      'estado': estado,
      'codigo_ibge': codigoIbge,
      'latitude': latitude,
      'longitude': longitude,
      'populacao': populacao,
    };
  }
}

