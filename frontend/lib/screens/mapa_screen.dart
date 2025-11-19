import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import 'package:flutter_map/flutter_map.dart';
import 'package:latlong2/latlong.dart';
import '../providers/casos_provider.dart';
import '../providers/municipios_provider.dart';

class MapaScreen extends StatefulWidget {
  const MapaScreen({super.key});

  @override
  State<MapaScreen> createState() => _MapaScreenState();
}

class _MapaScreenState extends State<MapaScreen> {
  final MapController _mapController = MapController();
  final List<Marker> _markers = [];
  int? _municipioSelecionado;

  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addPostFrameCallback((_) {
      context.read<CasosProvider>().carregarGeorreferenciamento();
      context.read<CasosProvider>().carregarHotspots();
    });
  }

  void _atualizarMapa() {
    final casosProvider = context.read<CasosProvider>();
    final georreferenciamento = casosProvider.georreferenciamento;
    final hotspots = casosProvider.hotspots;

    setState(() {
      _markers.clear();

      // Adicionar marcadores de casos
      for (var caso in georreferenciamento) {
        if (caso['latitude'] != null && caso['longitude'] != null) {
          final marker = Marker(
            point: LatLng(
              caso['latitude'].toDouble(),
              caso['longitude'].toDouble(),
            ),
            width: 40,
            height: 40,
            child: Tooltip(
              message: '${caso['tipo_doenca']}\n${caso['municipio']} - ${caso['bairro'] ?? ''}',
              child: Icon(
                Icons.location_on,
                color: caso['tipo_doenca'] == 'DENGUE' ? Colors.red : Colors.blue,
                size: 40,
              ),
            ),
          );
          _markers.add(marker);
        }
      }

      // Adicionar marcadores de hotspots
      for (var hotspot in hotspots) {
        final marker = Marker(
          point: LatLng(hotspot.latitude, hotspot.longitude),
          width: 50,
          height: 50,
          child: Tooltip(
            message: 'Hotspot: ${hotspot.bairro}\n${hotspot.totalCasos} casos',
            child: Icon(
              Icons.warning,
              color: Colors.orange,
              size: 50,
            ),
          ),
        );
        _markers.add(marker);
      }
    });
  }

  @override
  Widget build(BuildContext context) {
    final casosProvider = context.watch<CasosProvider>();
    final municipiosProvider = context.watch<MunicipiosProvider>();

    if (casosProvider.georreferenciamento.isNotEmpty ||
        casosProvider.hotspots.isNotEmpty) {
      WidgetsBinding.instance.addPostFrameCallback((_) => _atualizarMapa());
    }

    return Scaffold(
      appBar: AppBar(
        title: const Text('Mapa de Casos'),
        actions: [
          IconButton(
            icon: const Icon(Icons.refresh),
            onPressed: () {
              context.read<CasosProvider>().carregarGeorreferenciamento(
                    municipioId: _municipioSelecionado,
                  );
              context.read<CasosProvider>().carregarHotspots(
                    municipioId: _municipioSelecionado,
                  );
            },
          ),
        ],
      ),
      body: Column(
        children: [
          // Filtros
          Container(
            padding: const EdgeInsets.all(8),
            color: Colors.grey[100],
            child: Row(
              children: [
                Expanded(
                  child: DropdownButtonFormField<int>(
                    value: _municipioSelecionado,
                    decoration: const InputDecoration(
                      labelText: 'Município',
                      border: OutlineInputBorder(),
                      contentPadding: EdgeInsets.symmetric(
                        horizontal: 12,
                        vertical: 8,
                      ),
                    ),
                    items: [
                      const DropdownMenuItem<int>(
                        value: null,
                        child: Text('Todos'),
                      ),
                      ...municipiosProvider.municipios.map((m) =>
                          DropdownMenuItem<int>(
                            value: m.id,
                            child: Text(m.nome),
                          )),
                    ],
                    onChanged: (value) {
                      setState(() {
                        _municipioSelecionado = value;
                      });
                      context.read<CasosProvider>().carregarGeorreferenciamento(
                            municipioId: value,
                          );
                      context.read<CasosProvider>().carregarHotspots(
                            municipioId: value,
                          );
                    },
                  ),
                ),
              ],
            ),
          ),
          // Mapa
          Expanded(
            child: casosProvider.loading
                ? const Center(child: CircularProgressIndicator())
                : casosProvider.error != null
                    ? Center(
                        child: Text(
                          'Erro: ${casosProvider.error}',
                          style: const TextStyle(color: Colors.red),
                        ),
                      )
                    : FlutterMap(
                        mapController: _mapController,
                        options: MapOptions(
                          initialCenter: const LatLng(-5.1875, -37.3441), // Mossoró
                          initialZoom: 12.0,
                        ),
                        children: [
                          TileLayer(
                            urlTemplate: 'https://tile.openstreetmap.org/{z}/{x}/{y}.png',
                            userAgentPackageName: 'com.example.dengue_app',
                          ),
                          MarkerLayer(markers: _markers),
                        ],
                      ),
          ),
        ],
      ),
    );
  }
}
