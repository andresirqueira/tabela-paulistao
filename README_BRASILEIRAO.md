# Gerador de PDF - Brasileirão 2026

Script Python para gerar um PDF com os jogos do Campeonato Brasileiro 2026, organizando 2 rodadas por página para impressão, com escudos dos times.

## Instalação

1. Instale as dependências:
```bash
pip install -r requirements.txt
```

## Uso

Execute o script:
```bash
python gerar_pdf_brasileirao.py
```

O script gerará o PDF `brasileirao_2026.pdf` com os dados do arquivo `jogos_brasileirao.json`.

## Formato do arquivo JSON

O arquivo `jogos_brasileirao.json` deve seguir este formato:

```json
{
  "1": [
    ["Time Casa", "Time Visitante", "DD/MM/AAAA", "HH:MM"],
    ["Flamengo", "Palmeiras", "20/04/2026", "16:00"],
    ...
  ],
  "2": [
    ...
  ],
  ...
  "38": [
    ...
  ]
}
```

**Nota:** O Brasileirão tem 20 times e 38 rodadas (cada time joga contra todos os outros, ida e volta).

## Escudos dos Times

Para adicionar escudos aos times no PDF:

1. Coloque os arquivos de imagem dos escudos na pasta `escudos`
2. Os nomes dos arquivos devem seguir o padrão (sem espaços, com underscore):
   - `flamengo.png`
   - `palmeiras.png`
   - `corinthians.png`
   - `sao_paulo.png`
   - `santos.png`
   - `atletico_mg.png`
   - `atletico_pr.png`
   - `internacional.png`
   - `gremio.png`
   - `botafogo.png`
   - `fluminense.png`
   - `vasco.png`
   - `cruzeiro.png`
   - `bahia.png`
   - `fortaleza.png`
   - `bragantino.png`
   - `criciuma.png`
   - `juventude.png`
   - `vitoria.png`
   - E outros times que participarem

3. Formatos suportados: PNG (recomendado), JPG, JPEG, GIF
4. Tamanho recomendado: 100x100 ou 200x200 pixels

**Nota:** Se os escudos não forem encontrados, o PDF será gerado normalmente mostrando apenas os nomes dos times.

### Mapeamento de Nomes

O script tenta encontrar os escudos automaticamente. Se o nome do time no JSON for diferente do nome do arquivo, você pode editar o dicionário `MAPEAMENTO_ESCUDOS` no arquivo `gerar_pdf_brasileirao.py` para mapear os nomes corretamente.

Por exemplo, se no JSON você usar "Atlético-MG" mas o arquivo for `atletico_mg.png`, o mapeamento já está configurado. Se precisar adicionar mais variações, edite o dicionário.

## Logo do Brasileirão

Para adicionar um logo do campeonato no topo das páginas, coloque um arquivo na pasta `escudos` com um dos seguintes nomes:
- `logo_brasileirao_2026.png`
- `logo_brasileirao.png`
- `logo_cbf.png`

## Resultado

O PDF gerado terá:
- 2 rodadas por página
- Escudos dos times (se disponíveis)
- Tabela formatada com informações de cada jogo
- Tabela de classificação com 38 colunas (uma para cada rodada)
- Pronto para impressão em formato A4

## Diferenças do Script do Paulistão

- **Rodadas:** 38 rodadas (ao invés de 8)
- **Times:** 20 times (ao invés de 16)
- **Tabela de classificação:** 38 colunas (ao invés de 24)
- **Arquivo de dados:** `jogos_brasileirao.json` (ao invés de `jogos_paulistao.json`)
- **Arquivo de saída:** `brasileirao_2026.pdf` (ao invés de `paulistao_2026.pdf`)
