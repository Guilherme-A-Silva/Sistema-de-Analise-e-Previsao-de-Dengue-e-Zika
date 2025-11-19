"""
Script auxiliar para ajudar no download de dados do DataSUS
Instruções e links úteis
"""
import webbrowser
import os

print("=" * 60)
print("GUIA DE DOWNLOAD DE DADOS DO DATASUS")
print("=" * 60)
print()

print("1. Acesse o portal DataSUS:")
print("   https://datasus.saude.gov.br/")
print()

print("2. Para dados de Dengue/Zika:")
print("   - Vá em: Informações de Saúde (TABNET)")
print("   - Escolha: Epidemiológicas e Morbidade")
print("   - Selecione: Doenças de Notificação Compulsória")
print("   - Escolha: Dengue ou Zika")
print("   - Selecione período e região")
print("   - Exporte como CSV ou DBC")
print()

print("3. Links diretos úteis:")
print("   - TABNET: http://tabnet.datasus.gov.br/")
print("   - SINAN: http://portalsinan.saude.gov.br/")
print()

print("4. Após baixar os arquivos:")
print("   - Coloque-os na pasta 'dados/' do projeto")
print("   - Execute: python manage.py importar_todos_dados")
print()

print("5. Se o arquivo for DBC:")
print("   - Instale: pip install pyreadstat")
print("   - Execute: python manage.py buscar_dados_datasus arquivo.dbc --formato dbc")
print()

# Perguntar se quer abrir os links
resposta = input("Deseja abrir o portal DataSUS no navegador? (s/n): ")
if resposta.lower() == 's':
    webbrowser.open('https://datasus.saude.gov.br/')
    webbrowser.open('http://tabnet.datasus.gov.br/')

