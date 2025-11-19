import 'package:flutter/foundation.dart';
import '../models/municipio.dart';
import '../services/api_service.dart';

class MunicipiosProvider with ChangeNotifier {
  List<Municipio> _municipios = [];
  bool _loading = false;
  String? _error;

  List<Municipio> get municipios => _municipios;
  bool get loading => _loading;
  String? get error => _error;

  Future<void> carregarMunicipios() async {
    _loading = true;
    _error = null;
    notifyListeners();

    try {
      _municipios = await ApiService.getMunicipios();
      _error = null;
    } catch (e) {
      _error = e.toString();
    } finally {
      _loading = false;
      notifyListeners();
    }
  }

  Municipio? getMunicipioPorId(int id) {
    try {
      return _municipios.firstWhere((m) => m.id == id);
    } catch (e) {
      return null;
    }
  }
}

