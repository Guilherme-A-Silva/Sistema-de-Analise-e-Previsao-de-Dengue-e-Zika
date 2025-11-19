import 'package:flutter/material.dart';
import 'package:fl_chart/fl_chart.dart';
import 'package:provider/provider.dart';
import 'package:intl/intl.dart';
import '../providers/ml_provider.dart';
import '../providers/municipios_provider.dart';

class PredicoesScreen extends StatefulWidget {
  const PredicoesScreen({super.key});

  @override
  State<PredicoesScreen> createState() => _PredicoesScreenState();
}

class _PredicoesScreenState extends State<PredicoesScreen> {
  int? _municipioSelecionado;
  int? _modeloSelecionado;
  int _diasFuturos = 7;

  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addPostFrameCallback((_) {
      context.read<MunicipiosProvider>().carregarMunicipios();
      context.read<MLProvider>().carregarModelos();
      context.read<MLProvider>().carregarPredicoes();
    });
  }

  Future<void> _treinarModelo() async {
    if (_municipioSelecionado == null) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('Selecione um município')),
      );
      return;
    }

    try {
      final resultado = await context.read<MLProvider>().treinarLSTM(
            municipioId: _municipioSelecionado!,
          );
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Text(
              'Modelo treinado! Precisão: ${(resultado['precisao'] * 100).toStringAsFixed(1)}%',
            ),
          ),
        );
      }
    } catch (e) {
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(content: Text('Erro: $e')),
        );
      }
    }
  }

  Future<void> _fazerPredicao() async {
    if (_modeloSelecionado == null || _municipioSelecionado == null) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('Selecione modelo e município')),
      );
      return;
    }

    try {
      await context.read<MLProvider>().fazerPredicao(
            modeloId: _modeloSelecionado!,
            municipioId: _municipioSelecionado!,
            diasFuturos: _diasFuturos,
          );
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(content: Text('Predição realizada com sucesso!')),
        );
      }
    } catch (e) {
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(content: Text('Erro: $e')),
        );
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    final mlProvider = context.watch<MLProvider>();
    final municipiosProvider = context.watch<MunicipiosProvider>();

    return Scaffold(
      appBar: AppBar(
        title: const Text('Predições ML'),
      ),
      body: SingleChildScrollView(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            // Treinar Modelo
            Card(
              child: Padding(
                padding: const EdgeInsets.all(16),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      'Treinar Modelo LSTM',
                      style: Theme.of(context).textTheme.titleLarge,
                    ),
                    const SizedBox(height: 16),
                    DropdownButtonFormField<int>(
                      value: _municipioSelecionado,
                      decoration: const InputDecoration(
                        labelText: 'Município',
                        border: OutlineInputBorder(),
                      ),
                      items: municipiosProvider.municipios.map((m) =>
                          DropdownMenuItem<int>(
                            value: m.id,
                            child: Text(m.nome),
                          )).toList(),
                      onChanged: (value) {
                        setState(() {
                          _municipioSelecionado = value;
                        });
                      },
                    ),
                    const SizedBox(height: 16),
                    SizedBox(
                      width: double.infinity,
                      child: ElevatedButton(
                        onPressed:
                            mlProvider.treinando ? null : _treinarModelo,
                        child: mlProvider.treinando
                            ? const CircularProgressIndicator()
                            : const Text('Treinar Modelo'),
                      ),
                    ),
                  ],
                ),
              ),
            ),
            const SizedBox(height: 16),
            // Fazer Predição
            Card(
              child: Padding(
                padding: const EdgeInsets.all(16),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      'Fazer Predição',
                      style: Theme.of(context).textTheme.titleLarge,
                    ),
                    const SizedBox(height: 16),
                    DropdownButtonFormField<int>(
                      value: _modeloSelecionado,
                      decoration: const InputDecoration(
                        labelText: 'Modelo',
                        border: OutlineInputBorder(),
                      ),
                      items: mlProvider.modelos.map((m) =>
                          DropdownMenuItem<int>(
                            value: m.id,
                            child: Text('${m.nome} (${m.tipoModelo})'),
                          )).toList(),
                      onChanged: (value) {
                        setState(() {
                          _modeloSelecionado = value;
                        });
                      },
                    ),
                    const SizedBox(height: 16),
                    DropdownButtonFormField<int>(
                      value: _municipioSelecionado,
                      decoration: const InputDecoration(
                        labelText: 'Município',
                        border: OutlineInputBorder(),
                      ),
                      items: municipiosProvider.municipios.map((m) =>
                          DropdownMenuItem<int>(
                            value: m.id,
                            child: Text(m.nome),
                          )).toList(),
                      onChanged: (value) {
                        setState(() {
                          _municipioSelecionado = value;
                        });
                      },
                    ),
                    const SizedBox(height: 16),
                    TextFormField(
                      decoration: const InputDecoration(
                        labelText: 'Dias Futuros',
                        border: OutlineInputBorder(),
                      ),
                      keyboardType: TextInputType.number,
                      initialValue: _diasFuturos.toString(),
                      onChanged: (value) {
                        _diasFuturos = int.tryParse(value) ?? 7;
                      },
                    ),
                    const SizedBox(height: 16),
                    SizedBox(
                      width: double.infinity,
                      child: ElevatedButton(
                        onPressed: mlProvider.loading ? null : _fazerPredicao,
                        child: mlProvider.loading
                            ? const CircularProgressIndicator()
                            : const Text('Fazer Predição'),
                      ),
                    ),
                  ],
                ),
              ),
            ),
            const SizedBox(height: 16),
            // Gráfico de Predições
            if (mlProvider.predicoes.isNotEmpty)
              Card(
                child: Padding(
                  padding: const EdgeInsets.all(16),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(
                        'Predições',
                        style: Theme.of(context).textTheme.titleLarge,
                      ),
                      const SizedBox(height: 16),
                      SizedBox(
                        height: 300,
                        child: LineChart(
                          LineChartData(
                            lineBarsData: [
                              LineChartBarData(
                                spots: mlProvider.predicoes
                                    .asMap()
                                    .entries
                                    .map((entry) {
                                  return FlSpot(
                                    entry.key.toDouble(),
                                    entry.value.casosPrevistos,
                                  );
                                }).toList(),
                                isCurved: true,
                                color: Colors.orange,
                                dotData: const FlDotData(show: true),
                                belowBarData: BarAreaData(show: false),
                              ),
                            ],
                            titlesData: FlTitlesData(
                              leftTitles: const AxisTitles(
                                sideTitles: SideTitles(showTitles: true),
                              ),
                              bottomTitles: AxisTitles(
                                sideTitles: SideTitles(
                                  showTitles: true,
                                  getTitlesWidget: (value, meta) {
                                    if (value.toInt() <
                                        mlProvider.predicoes.length) {
                                      return Text(
                                        DateFormat('dd/MM').format(
                                          mlProvider.predicoes[value.toInt()]
                                              .dataPredicao,
                                        ),
                                      );
                                    }
                                    return const Text('');
                                  },
                                ),
                              ),
                            ),
                          ),
                        ),
                      ),
                    ],
                  ),
                ),
              ),
            // Lista de Predições
            if (mlProvider.predicoes.isNotEmpty)
              Card(
                child: Column(
                  children: [
                    Padding(
                      padding: const EdgeInsets.all(16),
                      child: Text(
                        'Detalhes das Predições',
                        style: Theme.of(context).textTheme.titleLarge,
                      ),
                    ),
                    ...mlProvider.predicoes.map((pred) => ListTile(
                          title: Text(
                            DateFormat('dd/MM/yyyy').format(pred.dataPredicao),
                          ),
                          subtitle: Text('${pred.municipioNome} - ${pred.modeloNome}'),
                          trailing: Text(
                            '${pred.casosPrevistos.toStringAsFixed(0)} casos',
                            style: const TextStyle(
                              fontWeight: FontWeight.bold,
                              fontSize: 16,
                            ),
                          ),
                        )),
                  ],
                ),
              ),
          ],
        ),
      ),
    );
  }
}

