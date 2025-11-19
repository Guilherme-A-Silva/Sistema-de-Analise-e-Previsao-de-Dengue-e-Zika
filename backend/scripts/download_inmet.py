"""
Script auxiliar para download de dados do INMET
"""
import webbrowser

print("=" * 60)
print("GUIA DE DOWNLOAD DE DADOS DO INMET")
print("=" * 60)
print()

print("1. Portal INMET:")
print("   https://portal.inmet.gov.br/")
print()

print("2. Para dados meteorológicos:")
print("   - Vá em: Dados Históricos")
print("   - Escolha: Estações Convencionais ou Automáticas")
print("   - Selecione a estação (ex: A338 para Mossoró)")
print("   - Escolha o período")
print("   - Baixe os dados")
print()

print("3. Estações principais do RN:")
print("   - Mossoró: A338")
print("   - Natal: A401")
print()

print("4. Após baixar:")
print("   - Coloque na pasta 'dados/'")
print("   - Execute: python manage.py buscar_dados_inmet --municipio 'Mossoró' --arquivo dados/clima.csv")
print()

print("5. API do INMET (se disponível):")
print("   - Execute: python manage.py buscar_dados_inmet --municipio 'Mossoró' --estacao A338")
print()

resposta = input("Deseja abrir o portal INMET? (s/n): ")
if resposta.lower() == 's':
    webbrowser.open('https://portal.inmet.gov.br/')

