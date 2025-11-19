import 'dart:convert';
import 'package:http/http.dart' as http;
import '../models/municipio.dart';
import '../models/caso_dengue.dart';
import '../models/estatisticas.dart';
import '../models/predicao.dart';

import '../config/app_config.dart';

class ApiService {
  static const String baseUrl = AppConfig.apiBaseUrl;
  static const String mlBaseUrl = AppConfig.mlBaseUrl;
  
  // Municipios
  static Future<List<Municipio>> getMunicipios() async {
    final response = await http.get(Uri.parse('$baseUrl/municipios/'));
    if (response.statusCode == 200) {
      final List<dynamic> data = json.decode(response.body)['results'] ?? json.decode(response.body);
      return data.map((json) => Municipio.fromJson(json)).toList();
    }
    throw Exception('Erro ao carregar municípios');
  }

  // Casos
  static Future<List<CasoDengue>> getCasos({
    int? municipioId,
    String? tipoDoenca,
    String? dataInicio,
    String? dataFim,
  }) async {
    final queryParams = <String, String>{};
    if (municipioId != null) queryParams['municipio'] = municipioId.toString();
    if (tipoDoenca != null) queryParams['tipo_doenca'] = tipoDoenca;
    if (dataInicio != null) queryParams['data_notificacao__gte'] = dataInicio;
    if (dataFim != null) queryParams['data_notificacao__lte'] = dataFim;

    final uri = Uri.parse('$baseUrl/casos/').replace(queryParameters: queryParams);
    final response = await http.get(uri);
    
    if (response.statusCode == 200) {
      final List<dynamic> data = json.decode(response.body)['results'] ?? json.decode(response.body);
      return data.map((json) => CasoDengue.fromJson(json)).toList();
    }
    throw Exception('Erro ao carregar casos');
  }

  static Future<List<EstatisticasCasos>> getEstatisticas({
    int? municipioId,
    String? dataInicio,
    String? dataFim,
    String? tipoDoenca,
  }) async {
    final queryParams = <String, String>{};
    if (municipioId != null) queryParams['municipio'] = municipioId.toString();
    if (dataInicio != null) queryParams['data_inicio'] = dataInicio;
    if (dataFim != null) queryParams['data_fim'] = dataFim;
    if (tipoDoenca != null) queryParams['tipo_doenca'] = tipoDoenca;

    final uri = Uri.parse('$baseUrl/casos/estatisticas/').replace(queryParameters: queryParams);
    final response = await http.get(uri);
    
    if (response.statusCode == 200) {
      final List<dynamic> data = json.decode(response.body);
      return data.map((json) => EstatisticasCasos.fromJson(json)).toList();
    }
    throw Exception('Erro ao carregar estatísticas');
  }

  static Future<List<Map<String, dynamic>>> getGeorreferenciamento({
    int? municipioId,
    String? dataInicio,
    String? dataFim,
    String? tipoDoenca,
  }) async {
    final queryParams = <String, String>{};
    if (municipioId != null) queryParams['municipio'] = municipioId.toString();
    if (dataInicio != null) queryParams['data_inicio'] = dataInicio;
    if (dataFim != null) queryParams['data_fim'] = dataFim;
    if (tipoDoenca != null) queryParams['tipo_doenca'] = tipoDoenca;

    final uri = Uri.parse('$baseUrl/casos/georreferenciamento/').replace(queryParameters: queryParams);
    final response = await http.get(uri);
    
    if (response.statusCode == 200) {
      return List<Map<String, dynamic>>.from(json.decode(response.body));
    }
    throw Exception('Erro ao carregar georreferenciamento');
  }

  static Future<List<Hotspot>> getHotspots({
    int? municipioId,
    double? raioKm,
    int? minCasos,
  }) async {
    final queryParams = <String, String>{};
    if (municipioId != null) queryParams['municipio'] = municipioId.toString();
    if (raioKm != null) queryParams['raio_km'] = raioKm.toString();
    if (minCasos != null) queryParams['min_casos'] = minCasos.toString();

    final uri = Uri.parse('$baseUrl/casos/hotspots/').replace(queryParameters: queryParams);
    final response = await http.get(uri);
    
    if (response.statusCode == 200) {
      final List<dynamic> data = json.decode(response.body);
      return data.map((json) => Hotspot.fromJson(json)).toList();
    }
    throw Exception('Erro ao carregar hotspots');
  }

  // ML Models
  static Future<List<ModeloML>> getModelos() async {
    final response = await http.get(Uri.parse('$mlBaseUrl/modelos/'));
    if (response.statusCode == 200) {
      final List<dynamic> data = json.decode(response.body)['results'] ?? json.decode(response.body);
      return data.map((json) => ModeloML.fromJson(json)).toList();
    }
    throw Exception('Erro ao carregar modelos');
  }

  static Future<Map<String, dynamic>> treinarLSTM({
    required int municipioId,
    String? dataInicio,
    String? dataFim,
    int sequenceLength = 30,
    int epochs = 100,
  }) async {
    final body = <String, dynamic>{
      'municipio_id': municipioId,
      'sequence_length': sequenceLength,
      'epochs': epochs,
    };
    if (dataInicio != null) body['data_inicio'] = dataInicio;
    if (dataFim != null) body['data_fim'] = dataFim;

    final response = await http.post(
      Uri.parse('$mlBaseUrl/modelos/treinar_lstm/'),
      headers: {'Content-Type': 'application/json'},
      body: json.encode(body),
    );
    
    if (response.statusCode == 201) {
      return json.decode(response.body);
    }
    throw Exception('Erro ao treinar modelo: ${response.body}');
  }

  static Future<List<Predicao>> fazerPredicao({
    required int modeloId,
    required int municipioId,
    int diasFuturos = 7,
  }) async {
    final body = {
      'municipio_id': municipioId,
      'dias_futuros': diasFuturos,
    };

    final response = await http.post(
      Uri.parse('$mlBaseUrl/modelos/$modeloId/prever/'),
      headers: {'Content-Type': 'application/json'},
      body: json.encode(body),
    );
    
    if (response.statusCode == 200) {
      final List<dynamic> data = json.decode(response.body);
      return data.map((json) => Predicao.fromJson(json)).toList();
    }
    throw Exception('Erro ao fazer predição: ${response.body}');
  }

  static Future<List<Predicao>> getPredicoes({
    int? municipioId,
    int? modeloId,
  }) async {
    final queryParams = <String, String>{};
    if (municipioId != null) queryParams['municipio'] = municipioId.toString();
    if (modeloId != null) queryParams['modelo'] = modeloId.toString();

    final uri = Uri.parse('$mlBaseUrl/predicoes/').replace(queryParameters: queryParams);
    final response = await http.get(uri);
    
    if (response.statusCode == 200) {
      final List<dynamic> data = json.decode(response.body)['results'] ?? json.decode(response.body);
      return data.map((json) => Predicao.fromJson(json)).toList();
    }
    throw Exception('Erro ao carregar predições');
  }
}

