import 'package:flutter/material.dart';
import 'package:fl_chart/fl_chart.dart';
import 'package:provider/provider.dart';
import 'package:intl/intl.dart';
import '../providers/casos_provider.dart';
import '../providers/municipios_provider.dart';

class EstatisticasScreen extends StatefulWidget {
  const EstatisticasScreen({super.key});

  @override
  State<EstatisticasScreen> createState() => _EstatisticasScreenState();
}

class _EstatisticasScreenState extends State<EstatisticasScreen> {
  int? _municipioSelecionado;
  DateTime? _dataInicio;
  DateTime? _dataFim;

  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addPostFrameCallback((_) {
      context.read<MunicipiosProvider>().carregarMunicipios();
      _carregarEstatisticas();
    });
  }

  void _carregarEstatisticas() {
    context.read<CasosProvider>().carregarEstatisticas(
          municipioId: _municipioSelecionado,
          dataInicio: _dataInicio?.toIso8601String().split('T')[0],
          dataFim: _dataFim?.toIso8601String().split('T')[0],
        );
  }

  @override
  Widget build(BuildContext context) {
    final casosProvider = context.watch<CasosProvider>();
    final municipiosProvider = context.watch<MunicipiosProvider>();

    return Scaffold(
      appBar: AppBar(
        title: const Text('Estatísticas'),
      ),
      body: Column(
        children: [
          // Filtros
          Container(
            padding: const EdgeInsets.all(16),
            color: Colors.grey[100],
            child: Column(
              children: [
                DropdownButtonFormField<int>(
                  value: _municipioSelecionado,
                  decoration: const InputDecoration(
                    labelText: 'Município',
                    border: OutlineInputBorder(),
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
                    _carregarEstatisticas();
                  },
                ),
                const SizedBox(height: 16),
                Row(
                  children: [
                    Expanded(
                      child: InkWell(
                        onTap: () async {
                          final date = await showDatePicker(
                            context: context,
                            initialDate: _dataInicio ?? DateTime.now(),
                            firstDate: DateTime(2020),
                            lastDate: DateTime.now(),
                          );
                          if (date != null) {
                            setState(() {
                              _dataInicio = date;
                            });
                            _carregarEstatisticas();
                          }
                        },
                        child: InputDecorator(
                          decoration: const InputDecoration(
                            labelText: 'Data Início',
                            border: OutlineInputBorder(),
                          ),
                          child: Text(
                            _dataInicio != null
                                ? DateFormat('dd/MM/yyyy').format(_dataInicio!)
                                : 'Selecione',
                          ),
                        ),
                      ),
                    ),
                    const SizedBox(width: 16),
                    Expanded(
                      child: InkWell(
                        onTap: () async {
                          final date = await showDatePicker(
                            context: context,
                            initialDate: _dataFim ?? DateTime.now(),
                            firstDate: DateTime(2020),
                            lastDate: DateTime.now(),
                          );
                          if (date != null) {
                            setState(() {
                              _dataFim = date;
                            });
                            _carregarEstatisticas();
                          }
                        },
                        child: InputDecorator(
                          decoration: const InputDecoration(
                            labelText: 'Data Fim',
                            border: OutlineInputBorder(),
                          ),
                          child: Text(
                            _dataFim != null
                                ? DateFormat('dd/MM/yyyy').format(_dataFim!)
                                : 'Selecione',
                          ),
                        ),
                      ),
                    ),
                  ],
                ),
              ],
            ),
          ),
          // Gráficos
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
                    : casosProvider.estatisticas.isEmpty
                        ? const Center(child: Text('Nenhum dado disponível'))
                        : ListView(
                            padding: const EdgeInsets.all(16),
                            children: [
                              // Gráfico de Pizza
                              Card(
                                child: Padding(
                                  padding: const EdgeInsets.all(16),
                                  child: Column(
                                    crossAxisAlignment:
                                        CrossAxisAlignment.start,
                                    children: [
                                      Text(
                                        'Distribuição de Casos',
                                        style: Theme.of(context)
                                            .textTheme
                                            .titleLarge,
                                      ),
                                      const SizedBox(height: 16),
                                      SizedBox(
                                        height: 300,
                                        child: PieChart(
                                          PieChartData(
                                            sections: casosProvider
                                                .estatisticas
                                                .map((stat) {
                                              return PieChartSectionData(
                                                value: stat.totalCasos
                                                    .toDouble(),
                                                title: stat.municipio,
                                                color: Colors.orange,
                                                radius: 100,
                                              );
                                            }).toList(),
                                          ),
                                        ),
                                      ),
                                    ],
                                  ),
                                ),
                              ),
                              const SizedBox(height: 16),
                              // Gráfico de Barras
                              Card(
                                child: Padding(
                                  padding: const EdgeInsets.all(16),
                                  child: Column(
                                    crossAxisAlignment:
                                        CrossAxisAlignment.start,
                                    children: [
                                      Text(
                                        'Comparativo por Tipo',
                                        style: Theme.of(context)
                                            .textTheme
                                            .titleLarge,
                                      ),
                                      const SizedBox(height: 16),
                                      SizedBox(
                                        height: 300,
                                        child: BarChart(
                                          BarChartData(
                                            alignment:
                                                BarChartAlignment.spaceAround,
                                            maxY: casosProvider.estatisticas
                                                    .isNotEmpty
                                                ? casosProvider
                                                        .estatisticas
                                                        .map((s) => s.totalCasos)
                                                        .reduce((a, b) =>
                                                            a > b ? a : b)
                                                    .toDouble() *
                                                    1.2
                                                : 100,
                                            barGroups: casosProvider
                                                .estatisticas
                                                .asMap()
                                                .entries
                                                .map((entry) {
                                              final stat = entry.value;
                                              return BarChartGroupData(
                                                x: entry.key,
                                                barRods: [
                                                  BarChartRodData(
                                                    toY: stat.casosDengue
                                                        .toDouble(),
                                                    color: Colors.red,
                                                    width: 20,
                                                  ),
                                                  BarChartRodData(
                                                    toY:
                                                        stat.casosZika.toDouble(),
                                                    color: Colors.blue,
                                                    width: 20,
                                                  ),
                                                ],
                                              );
                                            }).toList(),
                                          ),
                                        ),
                                      ),
                                    ],
                                  ),
                                ),
                              ),
                            ],
                          ),
          ),
        ],
      ),
    );
  }
}

