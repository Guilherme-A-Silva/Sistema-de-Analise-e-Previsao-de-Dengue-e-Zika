import 'package:flutter/foundation.dart';
import '../models/predicao.dart';
import '../services/api_service.dart';

class MLProvider with ChangeNotifier {
  List<ModeloML> _modelos = [];
  List<Predicao> _predicoes = [];
  bool _loading = false;
  bool _treinando = false;
  String? _error;

  List<ModeloML> get modelos => _modelos;
  List<Predicao> get predicoes => _predicoes;
  bool get loading => _loading;
  bool get treinando => _treinando;
  String? get error => _error;

  Future<void> carregarModelos() async {
    _loading = true;
    _error = null;
    notifyListeners();

    try {
      _modelos = await ApiService.getModelos();
      _error = null;
    } catch (e) {
      _error = e.toString();
    } finally {
      _loading = false;
      notifyListeners();
    }
  }

  Future<Map<String, dynamic>> treinarLSTM({
    required int municipioId,
    String? dataInicio,
    String? dataFim,
    int sequenceLength = 30,
    int epochs = 100,
  }) async {
    _treinando = true;
    _error = null;
    notifyListeners();

    try {
      final resultado = await ApiService.treinarLSTM(
        municipioId: municipioId,
        dataInicio: dataInicio,
        dataFim: dataFim,
        sequenceLength: sequenceLength,
        epochs: epochs,
      );
      await carregarModelos(); // Recarregar lista de modelos
      _error = null;
      return resultado;
    } catch (e) {
      _error = e.toString();
      rethrow;
    } finally {
      _treinando = false;
      notifyListeners();
    }
  }

  Future<void> fazerPredicao({
    required int modeloId,
    required int municipioId,
    int diasFuturos = 7,
  }) async {
    _loading = true;
    _error = null;
    notifyListeners();

    try {
      final novasPredicoes = await ApiService.fazerPredicao(
        modeloId: modeloId,
        municipioId: municipioId,
        diasFuturos: diasFuturos,
      );
      _predicoes = novasPredicoes;
      _error = null;
    } catch (e) {
      _error = e.toString();
    } finally {
      _loading = false;
      notifyListeners();
    }
  }

  Future<void> carregarPredicoes({
    int? municipioId,
    int? modeloId,
  }) async {
    _loading = true;
    _error = null;
    notifyListeners();

    try {
      _predicoes = await ApiService.getPredicoes(
        municipioId: municipioId,
        modeloId: modeloId,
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

