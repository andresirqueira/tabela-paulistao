# Calendário F1 2026 - Gerador de PDF

Script para gerar um PDF com o calendário completo da Fórmula 1 2026.

## Arquivos

- `calendario_f1_2026.json` - Dados do calendário (24 corridas + pré-temporada)
- `gerar_pdf_f1_2026.py` - Script Python para gerar o PDF
- `calendario_f1_2026.pdf` - PDF gerado (será criado ao executar o script)

## Requisitos

```bash
pip install reportlab
```

Ou use o arquivo `requirements.txt` existente.

## Como usar

```bash
python gerar_pdf_f1_2026.py
```

O PDF será gerado como `calendario_f1_2026.pdf`.

## Estrutura do PDF

O PDF contém:

1. **Pré-temporada** - Sessões de testes em Bahrain
2. **24 Corridas** - Todas as corridas do campeonato de 2026, organizadas em cards visuais

Cada corrida mostra:
- Round (número da corrida)
- Nome oficial da corrida
- Local e país
- Datas (início e fim)

## Personalização

### Adicionar logo da F1

Coloque um arquivo de imagem (PNG, JPG) com um dos seguintes nomes na pasta `logos/`:
- `logo_f1.png`
- `f1_logo.png`
- `formula1.png`
- `formula_1.png`

### Modificar dados

Edite o arquivo `calendario_f1_2026.json` para atualizar informações das corridas.

## Fonte dos dados

Dados baseados no calendário oficial da F1 2026 disponível em:
https://www.formula1.com/en/racing/2026

## Notas

- O calendário inclui a estreia de Madrid como GP da Espanha
- O GP do Canadá foi movido para maio (logo após Miami)
- Temporada vai de março a dezembro de 2026
- Nova regulamentação técnica será introduzida em 2026
