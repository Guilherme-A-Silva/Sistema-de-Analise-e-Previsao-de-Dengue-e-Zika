class Predicao {
  final int id;
  final int modeloId;
  final String modeloNome;
  final String modeloTipo;
  final int municipioId;
  final String municipioNome;
  final DateTime dataPredicao;
  final double casosPrevistos;
  final double? intervaloConfiancaMin;
  final double? intervaloConfiancaMax;
  final int? casosReais;
  final double? erro;

  Predicao({
    required this.id,
    required this.modeloId,
    required this.modeloNome,
    required this.modeloTipo,
    required this.municipioId,
    required this.municipioNome,
    required this.dataPredicao,
    required this.casosPrevistos,
    this.intervaloConfiancaMin,
    this.intervaloConfiancaMax,
    this.casosReais,
    this.erro,
  });

  factory Predicao.fromJson(Map<String, dynamic> json) {
    return Predicao(
      id: json['id'],
      modeloId: json['modelo'],
      modeloNome: json['modelo_nome'] ?? '',
      modeloTipo: json['modelo_tipo'] ?? '',
      municipioId: json['municipio'],
      municipioNome: json['municipio_nome'] ?? '',
      dataPredicao: DateTime.parse(json['data_predicao']),
      casosPrevistos: json['casos_previstos']?.toDouble() ?? 0.0,
      intervaloConfiancaMin: json['intervalo_confianca_min']?.toDouble(),
      intervaloConfiancaMax: json['intervalo_confianca_max']?.toDouble(),
      casosReais: json['casos_reais'],
      erro: json['erro']?.toDouble(),
    );
  }
}

class ModeloML {
  final int id;
  final String nome;
  final String tipoModelo;
  final int? municipioId;
  final String? municipioNome;
  final double? precisao;
  final double? mae;
  final double? mse;
  final double? r2Score;
  final bool ativo;
  final DateTime dataTreinamento;

  ModeloML({
    required this.id,
    required this.nome,
    required this.tipoModelo,
    this.municipioId,
    this.municipioNome,
    this.precisao,
    this.mae,
    this.mse,
    this.r2Score,
    required this.ativo,
    required this.dataTreinamento,
  });

  factory ModeloML.fromJson(Map<String, dynamic> json) {
    return ModeloML(
      id: json['id'],
      nome: json['nome'],
      tipoModelo: json['tipo_modelo'],
      municipioId: json['municipio'],
      municipioNome: json['municipio_nome'],
      precisao: json['precisao']?.toDouble(),
      mae: json['mae']?.toDouble(),
      mse: json['mse']?.toDouble(),
      r2Score: json['r2_score']?.toDouble(),
      ativo: json['ativo'] ?? true,
      dataTreinamento: DateTime.parse(json['data_treinamento']),
    );
  }
}

