import 'package:flutter/foundation.dart';
import '../models/caso_dengue.dart';
import '../models/estatisticas.dart';
import '../services/api_service.dart';

class CasosProvider with ChangeNotifier {
  List<CasoDengue> _casos = [];
  List<EstatisticasCasos> _estatisticas = [];
  List<Hotspot> _hotspots = [];
  List<Map<String, dynamic>> _georreferenciamento = [];
  bool _loading = false;
  String? _error;

  List<CasoDengue> get casos => _casos;
  List<EstatisticasCasos> get estatisticas => _estatisticas;
  List<Hotspot> get hotspots => _hotspots;
  List<Map<String, dynamic>> get georreferenciamento => _georreferenciamento;
  bool get loading => _loading;
  String? get error => _error;

  Future<void> carregarCasos({
    int? municipioId,
    String? tipoDoenca,
    String? dataInicio,
    String? dataFim,
  }) async {
    _loading = true;
    _error = null;
    notifyListeners();

    try {
      _casos = await ApiService.getCasos(
        municipioId: municipioId,
        tipoDoenca: tipoDoenca,
        dataInicio: dataInicio,
        dataFim: dataFim,
      );
      _error = null;
    } catch (e) {
      _error = e.toString();
    } finally {
      _loading = false;
      notifyListeners();
    }
  }

  Future<void> carregarEstatisticas({
    int? municipioId,
    String? dataInicio,
    String? dataFim,
    String? tipoDoenca,
  }) async {
    _loading = true;
    _error = null;
    notifyListeners();

    try {
      _estatisticas = await ApiService.getEstatisticas(
        municipioId: municipioId,
        dataInicio: dataInicio,
        dataFim: dataFim,
        tipoDoenca: tipoDoenca,
      );
      _error = null;
    } catch (e) {
      _error = e.toString();
    } finally {
      _loading = false;
      notifyListeners();
    }
  }

  Future<void> carregarGeorreferenciamento({
    int? municipioId,
    String? dataInicio,
    String? dataFim,
    String? tipoDoenca,
  }) async {
    _loading = true;
    _error = null;
    notifyListeners();

    try {
      _georreferenciamento = await ApiService.getGeorreferenciamento(
        municipioId: municipioId,
        dataInicio: dataInicio,
        dataFim: dataFim,
        tipoDoenca: tipoDoenca,
      );
      _error = null;
    } catch (e) {
      _error = e.toString();
    } finally {
      _loading = false;
      notifyListeners();
    }
  }

  Future<void> carregarHotspots({
    int? municipioId,
    double? raioKm,
    int? minCasos,
  }) async {
    _loading = true;
    _error = null;
    notifyListeners();

    try {
      _hotspots = await ApiService.getHotspots(
        municipioId: municipioId,
        raioKm: raioKm,
        minCasos: minCasos,
      );
      _error = null;
    } catch (e) {
      _error = e.toString();
    } finally {
      _loading = false;
      notifyListeners();
    }
  }
}

