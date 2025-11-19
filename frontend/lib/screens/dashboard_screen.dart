import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../providers/municipios_provider.dart';
import '../providers/casos_provider.dart';
import '../providers/ml_provider.dart';

class DashboardScreen extends StatefulWidget {
  const DashboardScreen({super.key});

  @override
  State<DashboardScreen> createState() => _DashboardScreenState();
}

class _DashboardScreenState extends State<DashboardScreen> {
  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addPostFrameCallback((_) {
      context.read<MunicipiosProvider>().carregarMunicipios();
      context.read<CasosProvider>().carregarEstatisticas();
      context.read<MLProvider>().carregarModelos();
    });
  }

  @override
  Widget build(BuildContext context) {
    final municipiosProvider = context.watch<MunicipiosProvider>();
    final casosProvider = context.watch<CasosProvider>();
    final mlProvider = context.watch<MLProvider>();

    return Scaffold(
      appBar: AppBar(
        title: const Text('Dashboard - Dengue e Zika'),
      ),
      body: RefreshIndicator(
        onRefresh: () async {
          await municipiosProvider.carregarMunicipios();
          await casosProvider.carregarEstatisticas();
          await mlProvider.carregarModelos();
        },
        child: SingleChildScrollView(
          physics: const AlwaysScrollableScrollPhysics(),
          padding: const EdgeInsets.all(16),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              // Resumo Geral
              Card(
                child: Padding(
                  padding: const EdgeInsets.all(16),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(
                        'Resumo Geral',
                        style: Theme.of(context).textTheme.titleLarge,
                      ),
                      const SizedBox(height: 16),
                      if (casosProvider.loading)
                        const Center(child: CircularProgressIndicator())
                      else if (casosProvider.error != null)
                        Text(
                          'Erro: ${casosProvider.error}',
                          style: TextStyle(color: Colors.red),
                        )
                      else if (casosProvider.estatisticas.isEmpty)
                        const Text('Nenhum dado disponível')
                      else
                        ...casosProvider.estatisticas.map((stat) => Padding(
                              padding: const EdgeInsets.symmetric(vertical: 8),
                              child: Column(
                                crossAxisAlignment: CrossAxisAlignment.start,
                                children: [
                                  Text(
                                    stat.municipio,
                                    style: const TextStyle(
                                      fontSize: 18,
                                      fontWeight: FontWeight.bold,
                                    ),
                                  ),
                                  const SizedBox(height: 8),
                                  Row(
                                    mainAxisAlignment:
                                        MainAxisAlignment.spaceAround,
                                    children: [
                                      _buildStatCard(
                                        context,
                                        'Total',
                                        stat.totalCasos.toString(),
                                        Colors.orange,
                                      ),
                                      _buildStatCard(
                                        context,
                                        'Dengue',
                                        stat.casosDengue.toString(),
                                        Colors.red,
                                      ),
                                      _buildStatCard(
                                        context,
                                        'Zika',
                                        stat.casosZika.toString(),
                                        Colors.blue,
                                      ),
                                    ],
                                  ),
                                  const SizedBox(height: 8),
                                  Text(
                                    'Taxa de Incidência: ${stat.taxaIncidencia.toStringAsFixed(2)} por 100.000 hab.',
                                    style: Theme.of(context).textTheme.bodyMedium,
                                  ),
                                ],
                              ),
                            )),
                    ],
                  ),
                ),
              ),
              const SizedBox(height: 16),
              // Modelos de ML
              Card(
                child: Padding(
                  padding: const EdgeInsets.all(16),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(
                        'Modelos de Machine Learning',
                        style: Theme.of(context).textTheme.titleLarge,
                      ),
                      const SizedBox(height: 16),
                      if (mlProvider.loading)
                        const Center(child: CircularProgressIndicator())
                      else if (mlProvider.error != null)
                        Text(
                          'Erro: ${mlProvider.error}',
                          style: TextStyle(color: Colors.red),
                        )
                      else if (mlProvider.modelos.isEmpty)
                        const Text('Nenhum modelo disponível')
                      else
                        ...mlProvider.modelos.map((modelo) => ListTile(
                              title: Text(modelo.nome),
                              subtitle: Text(
                                '${modelo.tipoModelo} - ${modelo.municipioNome ?? "Geral"}',
                              ),
                              trailing: modelo.precisao != null
                                  ? Chip(
                                      label: Text(
                                        '${(modelo.precisao! * 100).toStringAsFixed(1)}%',
                                      ),
                                      backgroundColor: modelo.precisao! > 0.8
                                          ? Colors.green
                                          : Colors.orange,
                                    )
                                  : null,
                            )),
                    ],
                  ),
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }

  Widget _buildStatCard(
    BuildContext context,
    String label,
    String value,
    Color color,
  ) {
    return Column(
      children: [
        Container(
          padding: const EdgeInsets.all(12),
          decoration: BoxDecoration(
            color: color.withOpacity(0.1),
            borderRadius: BorderRadius.circular(8),
          ),
          child: Text(
            value,
            style: TextStyle(
              fontSize: 24,
              fontWeight: FontWeight.bold,
              color: color,
            ),
          ),
        ),
        const SizedBox(height: 4),
        Text(
          label,
          style: Theme.of(context).textTheme.bodySmall,
        ),
      ],
    );
  }
}

