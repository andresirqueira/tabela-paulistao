#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script para gerar PDF com jogos do Brasileirão 2026
2 rodadas por página para impressão
"""

from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.units import cm, mm
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak, Image, KeepTogether
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.pdfgen import canvas
from datetime import datetime
import json
import os

# Mapeamento de nomes dos times para nomes de arquivos de escudos
# Adapte conforme os nomes dos arquivos de escudos que você tiver
MAPEAMENTO_ESCUDOS = {
    # Times tradicionais do Brasileirão
    "Atlético-MG": "atletico_mg",
    "Atlético Mineiro": "atletico_mg",
    "Atletico-MG": "atletico_mg",
    "Atletico Mineiro": "atletico_mg",
    "Atlético-PR": "atletico_pr",
    "Atlético Paranaense": "atletico_pr",
    "Atletico-PR": "atletico_pr",
    "Atletico Paranaense": "atletico_pr",
    "Athletico-PR": "athletico_pr",
    "Athletico Paranaense": "athletico_pr",
    "Bahia": "bahia",
    "Botafogo": "botafogo",
    "Botafogo-RJ": "botafogo",
    "Bragantino": "bragantino",
    "Red Bull Bragantino": "bragantino",
    "Chapecoense": "chapecoense",
    "Corinthians": "corinthians",
    "Coritiba": "coritiba",
    "Criciúma": "criciuma",
    "Cruzeiro": "cruzeiro",
    "Flamengo": "flamengo",
    "Fluminense": "fluminense",
    "Fortaleza": "fortaleza",
    "Grêmio": "gremio",
    "Internacional": "internacional",
    "Inter": "internacional",
    "Juventude": "juventude",
    "Mirassol": "mirassol",
    "Palmeiras": "palmeiras",
    "Remo": "remo",
    "Santos": "santos",
    "São Paulo": "sao_paulo",
    "Sao Paulo": "sao_paulo",
    "Vasco": "vasco",
    "Vasco da Gama": "vasco",
    "Vitória": "vitoria",
    # Adicione mais times conforme necessário
}

JOGOS_BRASILEIRAO_2026 = {
    # Estrutura de exemplo - preencha com os jogos reais
    # Formato: {rodada: [(time_casa, time_visitante, data, horario), ...]}
    1: [],
    2: [],
    # ... até 38 rodadas
}


def carregar_logo_brasileirao(largura_max=8*cm):
    """Carrega o logo do Brasileirão da pasta escudos"""
    pasta_escudos = "escudos"
    extensoes = ['.png', '.jpg', '.jpeg', '.gif']
    nomes_possiveis = ['logo_brasileirao_2026', 'logo_brasileirao', 'brasileirao', 'brasileirão', 'logo_brasileirão', 'logo_cbf']
    
    if os.path.exists(pasta_escudos):
        for nome in nomes_possiveis:
            for ext in extensoes:
                caminho = os.path.join(pasta_escudos, f"{nome}{ext}")
                if os.path.exists(caminho):
                    try:
                        # Carrega a imagem e ajusta a largura mantendo proporção
                        img = Image(caminho)
                        # Calcula altura proporcional
                        ratio = img.imageWidth / img.imageHeight
                        altura = largura_max / ratio
                        img = Image(caminho, width=largura_max, height=altura)
                        img.hAlign = 'CENTER'
                        return img
                    except Exception as e:
                        print(f"Erro ao carregar logo: {e}")
                        pass
    
    return None


def carregar_escudo(time_nome, tamanho=0.8*cm):
    """Carrega o escudo de um time"""
    # Tenta diferentes variações do nome
    nomes_tentativa = [
        time_nome,
        MAPEAMENTO_ESCUDOS.get(time_nome, time_nome.lower().replace(" ", "_").replace("-", "_")),
    ]
    
    # Extensões de imagem suportadas
    extensoes = ['.png', '.jpg', '.jpeg', '.gif']
    
    # Tenta encontrar o arquivo na pasta escudos
    pasta_escudos = "escudos"
    if os.path.exists(pasta_escudos):
        for nome in nomes_tentativa:
            for ext in extensoes:
                caminho = os.path.join(pasta_escudos, f"{nome}{ext}")
                if os.path.exists(caminho):
                    try:
                        img = Image(caminho, width=tamanho, height=tamanho)
                        img.hAlign = 'CENTER'
                        return img
                    except:
                        pass
    
    # Se não encontrar, retorna None (será exibido apenas o nome)
    return None


def criar_celula_time(time_nome, tamanho_escudo=1.0*cm, cor_texto=colors.black):
    """Cria uma célula com escudo ao lado do nome do time"""
    escudo = carregar_escudo(time_nome, tamanho_escudo)
    estilos = getSampleStyleSheet()
    
    # Estilo para o nome do time
    estilo_time = ParagraphStyle(
        'TimeStyle',
        parent=estilos['Normal'],
        fontSize=10,
        textColor=cor_texto,
        fontName='Helvetica-Bold',
        leading=12,
        alignment=TA_LEFT
    )
    
    if escudo:
        # Cria uma tabela horizontal: escudo | nome
        celula_dados = [[escudo, Paragraph(time_nome, estilo_time)]]
        celula_tabela = Table(celula_dados, colWidths=[tamanho_escudo, None])
        celula_tabela.setStyle(TableStyle([
            ('ALIGN', (0, 0), (0, 0), 'CENTER'),  # Escudo centralizado
            ('ALIGN', (1, 0), (1, 0), 'LEFT'),    # Nome à esquerda
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('LEFTPADDING', (0, 0), (-1, -1), 2),  # Padding reduzido
            ('RIGHTPADDING', (0, 0), (-1, -1), 2),
            ('TOPPADDING', (0, 0), (-1, -1), 2),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 2),
        ]))
        return celula_tabela
    else:
        # Se não tiver escudo, retorna apenas o nome
        return Paragraph(time_nome, estilo_time)


def formatar_data_hora(data_str, horario_str):
    """Formata data e hora sem dia da semana"""
    # Converte "10/01/2026" para "10/01"
    try:
        dia, mes, ano = data_str.split('/')
        data_formatada = f"{dia}/{mes}"
    except:
        data_formatada = data_str
    
    return f"{data_formatada}\n{horario_str}"


def criar_card_jogo(casa, visitante, data, horario, largura_card):
    """Cria um card individual para um jogo no formato da imagem"""
    estilos = getSampleStyleSheet()
    
    # Verifica se o jogo envolve o Corinthians para destacar
    eh_corinthians = "Corinthians" in casa or "Corinthians" in visitante
    
    # Cria células para os times
    celula_casa = criar_celula_time(casa, tamanho_escudo=0.7*cm)
    celula_visitante = criar_celula_time(visitante, tamanho_escudo=0.7*cm)
    
    # Formata data e hora
    estilo_data = ParagraphStyle(
        'DataStyle',
        parent=estilos['Normal'],
        fontSize=9,
        textColor=colors.black,
        fontName='Helvetica',
        alignment=TA_LEFT,
        leading=11
    )
    data_hora = formatar_data_hora(data, horario)
    celula_data_hora = Paragraph(data_hora, estilo_data)
    
    # Layout do card: [Times (esquerda)] [Data/Hora (direita)]
    # Times empilhados verticalmente à esquerda, data/hora à direita
    largura_times = largura_card * 0.70
    largura_data = largura_card * 0.30
    
    dados_card = [
        [celula_casa, celula_data_hora],
        [celula_visitante, ""]
    ]
    
    card = Table(dados_card, colWidths=[largura_times, largura_data])
    
    # Estilo do card - destaque sutil para jogos do Corinthians
    if eh_corinthians:
        # Cor de fundo levemente mais escura para destacar
        cor_fundo = colors.HexColor('#E8E8E8')  # Cinza um pouco mais escuro
        cor_borda = colors.HexColor('#666666')  # Borda um pouco mais escura
        espessura_borda = 1.5  # Borda um pouco mais grossa
    else:
        cor_fundo = colors.HexColor('#F5F5F5')  # Cinza muito claro
        cor_borda = colors.HexColor('#888888')  # Borda cinza clara
        espessura_borda = 1
    
    estilo_card = TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), cor_fundo),
        ('VALIGN', (0, 0), (0, 1), 'TOP'),  # Times alinhados ao topo
        ('VALIGN', (1, 0), (1, 0), 'TOP'),  # Data/hora alinhada ao topo
        ('ALIGN', (1, 0), (1, 0), 'LEFT'),  # Data/hora à esquerda
        ('LEFTPADDING', (0, 0), (-1, -1), 3),  # Padding reduzido
        ('RIGHTPADDING', (0, 0), (-1, -1), 3),
        ('TOPPADDING', (0, 0), (-1, -1), 3),  # Padding reduzido
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
        # Borda externa para separar os jogos
        ('BOX', (0, 0), (-1, -1), espessura_borda, cor_borda),
        # Bordas internas sutis
        ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#CCCCCC')),
    ])
    
    card.setStyle(estilo_card)
    return card


def extrair_times_unicos(jogos):
    """Extrai todos os times únicos dos jogos"""
    times = set()
    for rodada in jogos.values():
        for jogo in rodada:
            if len(jogo) >= 2:
                times.add(jogo[0])  # Time casa
                times.add(jogo[1])  # Time visitante
    return sorted(list(times))


def criar_tabela_classificacao(times, inicio_coluna=1, fim_coluna=45, titulo_pagina=""):
    """Cria uma tabela de classificação com escudo e nome do time + colunas numeradas em modo paisagem"""
    estilos = getSampleStyleSheet()
    
    # Título da tabela
    estilo_titulo = ParagraphStyle(
        'TituloClassificacao',
        parent=estilos['Normal'],
        fontSize=14,
        textColor=colors.black,
        fontName='Helvetica-Bold',
        alignment=TA_CENTER
    )
    if titulo_pagina:
        titulo = Paragraph(titulo_pagina, estilo_titulo)
    else:
        titulo = Paragraph("CLASSIFICAÇÃO - BRASILEIRÃO 2026", estilo_titulo)
    
    # Cabeçalho da tabela
    estilo_cabecalho = ParagraphStyle(
        'CabecalhoClassificacao',
        parent=estilos['Normal'],
        fontSize=7,
        textColor=colors.black,
        fontName='Helvetica-Bold',
        alignment=TA_CENTER
    )
    
    # Cria cabeçalho com Time e colunas numeradas
    # Em modo paisagem, landscape(A4)[0] é a largura (que é A4[1] em portrait)
    largura_pagina_landscape = landscape(A4)[0] - 2*cm  # Largura em landscape
    largura_time = 3.5*cm  # Reduzido para dar mais espaço às colunas
    largura_restante = largura_pagina_landscape - largura_time
    num_colunas = fim_coluna - inicio_coluna + 1
    largura_coluna_vazia = largura_restante / num_colunas  # Divide o espaço restante
    
    # Cabeçalho: Time + números do range especificado
    cabecalho = ["Time"] + [str(i) for i in range(inicio_coluna, fim_coluna + 1)]
    
    dados_tabela = [cabecalho]
    
    # Adiciona cada time com seu escudo e células vazias
    for time in times:
        celula_time = criar_celula_time(time, tamanho_escudo=0.4*cm, cor_texto=colors.black)
        linha = [celula_time] + [""] * num_colunas
        dados_tabela.append(linha)
    
    # Cria a tabela com todas as colunas
    col_widths = [largura_time] + [largura_coluna_vazia] * num_colunas
    
    tabela = Table(dados_tabela, colWidths=col_widths)
    
    # Estilo da tabela
    cor_fundo_cabecalho = colors.HexColor('#E0E0E0')  # Cinza claro para cabeçalho
    cor_fundo = colors.HexColor('#F5F5F5')  # Cinza muito claro
    estilo = TableStyle([
        # Cabeçalho
        ('BACKGROUND', (0, 0), (-1, 0), cor_fundo_cabecalho),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.black),
        ('ALIGN', (0, 0), (0, 0), 'LEFT'),    # Time à esquerda
        ('ALIGN', (1, 0), (-1, 0), 'CENTER'), # Números centralizados
        ('ALIGN', (0, 1), (-1, -1), 'LEFT'),  # Linhas dos times
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (0, 0), 9),       # Time menor
        ('FONTSIZE', (1, 0), (-1, 0), 6),      # Números menores
        ('BOTTOMPADDING', (0, 0), (-1, 0), 4),
        ('TOPPADDING', (0, 0), (-1, 0), 4),
        
        # Linhas dos times
        ('BACKGROUND', (0, 1), (-1, -1), cor_fundo),
        ('BOTTOMPADDING', (0, 1), (-1, -1), 3),
        ('TOPPADDING', (0, 1), (-1, -1), 3),
        ('LEFTPADDING', (0, 1), (-1, -1), 3),
        ('RIGHTPADDING', (0, 1), (-1, -1), 3),
        
        # Bordas
        ('BOX', (0, 0), (-1, -1), 1, colors.HexColor('#888888')),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#CCCCCC')),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        
        # Alternância de cores nas linhas
        ('ROWBACKGROUNDS', (1, 1), (-1, -1), [colors.white, cor_fundo]),
    ])
    
    tabela.setStyle(estilo)
    
    return KeepTogether([titulo, Spacer(1, 0.3*cm), tabela])


def criar_tabela_rodada(rodada_num, jogos_rodada, total_rodadas=38):
    """Cria uma tabela formatada para uma rodada com 2 jogos por linha"""
    estilos = getSampleStyleSheet()
    estilo_titulo = ParagraphStyle(
        'TituloRodada',
        parent=estilos['Normal'],
        fontSize=12,
        textColor=colors.black,
        fontName='Helvetica-Bold',
        alignment=TA_LEFT
    )
    
    # Calcula largura dos cards (2 por linha com espaço entre eles)
    largura_pagina = A4[0] - 2*cm
    largura_card = (largura_pagina - 0.5*cm) / 2  # 2 cards com espaço entre
    
    # Organiza jogos em pares (2 por linha)
    linhas = []
    for i in range(0, len(jogos_rodada), 2):
        linha_jogos = []
        
        # Primeiro jogo da linha
        jogo1 = jogos_rodada[i]
        if len(jogo1) == 5:
            casa1, visitante1, data1, horario1, local1 = jogo1
        else:
            casa1, visitante1, data1, horario1 = jogo1
        
        card1 = criar_card_jogo(casa1, visitante1, data1, horario1, largura_card)
        linha_jogos.append(card1)
        
        # Segundo jogo da linha (se existir)
        if i + 1 < len(jogos_rodada):
            jogo2 = jogos_rodada[i + 1]
            if len(jogo2) == 5:
                casa2, visitante2, data2, horario2, local2 = jogo2
            else:
                casa2, visitante2, data2, horario2 = jogo2
            
            card2 = criar_card_jogo(casa2, visitante2, data2, horario2, largura_card)
            linha_jogos.append(card2)
        else:
            # Se não tiver segundo jogo, adiciona célula vazia
            linha_jogos.append(Spacer(1, 0))
        
        linhas.append(linha_jogos)
    
    # Cria tabela principal com 2 colunas
    tabela_principal = Table(linhas, colWidths=[largura_card, largura_card])
    
    # Estilo da tabela principal - espaçamento reduzido entre cards
    estilo_principal = TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('LEFTPADDING', (0, 0), (0, -1), 0),  # Sem padding esquerdo no primeiro card
        ('RIGHTPADDING', (0, 0), (0, -1), 0.15*cm),  # Espaço reduzido à direita
        ('LEFTPADDING', (1, 0), (1, -1), 0.15*cm),  # Espaço reduzido à esquerda
        ('RIGHTPADDING', (1, 0), (1, -1), 0),  # Sem padding direito no segundo card
        ('TOPPADDING', (0, 0), (-1, -1), 0.1*cm),  # Espaço acima reduzido
        ('BOTTOMPADDING', (0, 0), (-1, -1), 0.1*cm),  # Espaço abaixo reduzido
    ])
    
    tabela_principal.setStyle(estilo_principal)
    
    # Envolve com título da rodada - espaçamento reduzido
    titulo_rodada = Paragraph(f"Rodada {rodada_num} de {total_rodadas}", estilo_titulo)
    
    return KeepTogether([titulo_rodada, Spacer(1, 0.2*cm), tabela_principal])


class PDFComFundoClaro(SimpleDocTemplate):
    """Classe customizada - fundo branco para economizar tinta"""
    def onFirstPage(self, canvas, doc):
        pass  # Fundo branco padrão
    
    def onLaterPages(self, canvas, doc):
        pass  # Fundo branco padrão


def gerar_pdf(jogos, nome_arquivo="brasileirao_2026.pdf"):
    """Gera o PDF com 2 rodadas por página - fundo branco para economizar tinta"""
    doc = PDFComFundoClaro(
        nome_arquivo,
        pagesize=A4,
        rightMargin=1*cm,
        leftMargin=1*cm,
        topMargin=1.5*cm,
        bottomMargin=1.5*cm
    )
    
    # Container para os elementos do PDF
    elementos = []
    
    # Carrega o logo do Brasileirão (menor para economizar espaço)
    logo_brasileirao = carregar_logo_brasileirao(largura_max=6*cm)
    
    # Agrupa rodadas de 2 em 2
    rodadas = sorted(jogos.keys())
    rodadas_por_pagina = 2
    total_rodadas = max(rodadas) if rodadas else 38
    
    for i in range(0, len(rodadas), rodadas_por_pagina):
        # Adiciona o logo no início de cada página (apenas uma vez)
        if logo_brasileirao:
            elementos.append(logo_brasileirao)
            elementos.append(Spacer(1, 0.2*cm))
        else:
            # Se não tiver logo, adiciona título
            estilos = getSampleStyleSheet()
            estilo_titulo = ParagraphStyle(
                'TituloPrincipal',
                parent=estilos['Heading1'],
                fontSize=16,
                textColor=colors.black,
                fontName='Helvetica-Bold',
                alignment=TA_CENTER
            )
            titulo = Paragraph("BRASILEIRÃO 2026", estilo_titulo)
            elementos.append(titulo)
            elementos.append(Spacer(1, 0.2*cm))
        
        # Adiciona as rodadas da página
        rodadas_pagina = rodadas[i:i+rodadas_por_pagina]
        
        for rodada_num in rodadas_pagina:
            tabela_rodada = criar_tabela_rodada(rodada_num, jogos[rodada_num], total_rodadas)
            elementos.append(tabela_rodada)
            elementos.append(Spacer(1, 0.3*cm))  # Espaçamento reduzido entre rodadas
        
        # Adiciona quebra de página (exceto na última página)
        if i + rodadas_por_pagina < len(rodadas):
            elementos.append(PageBreak())
    
    # Gera o PDF com as rodadas
    doc.build(elementos)
    
    # Cria páginas separadas em landscape para a tabela de classificação
    # Primeira página: colunas 1-45
    doc_classificacao_p1 = PDFComFundoClaro(
        nome_arquivo.replace('.pdf', '_class_p1_temp.pdf'),
        pagesize=landscape(A4),
        rightMargin=1*cm,
        leftMargin=1*cm,
        topMargin=0.8*cm,
        bottomMargin=0.8*cm
    )
    
    elementos_classificacao_p1 = []
    
    # Adiciona logo na primeira página de classificação
    if logo_brasileirao:
        logo_classificacao = carregar_logo_brasileirao(largura_max=5*cm)
        elementos_classificacao_p1.append(logo_classificacao)
        elementos_classificacao_p1.append(Spacer(1, 0.2*cm))
    
    # Extrai todos os times únicos e cria tabela de classificação (1-45)
    times = extrair_times_unicos(jogos)
    tabela_classificacao_p1 = criar_tabela_classificacao(times, 1, 45, "CLASSIFICAÇÃO - BRASILEIRÃO 2026 (Pontos 1-45)")
    elementos_classificacao_p1.append(tabela_classificacao_p1)
    
    # Gera o PDF da primeira página de classificação
    doc_classificacao_p1.build(elementos_classificacao_p1)
    
    # Segunda página: colunas 46-90
    doc_classificacao_p2 = PDFComFundoClaro(
        nome_arquivo.replace('.pdf', '_class_p2_temp.pdf'),
        pagesize=landscape(A4),
        rightMargin=1*cm,
        leftMargin=1*cm,
        topMargin=0.8*cm,
        bottomMargin=0.8*cm
    )
    
    elementos_classificacao_p2 = []
    
    # Adiciona logo na segunda página de classificação
    if logo_brasileirao:
        logo_classificacao_p2 = carregar_logo_brasileirao(largura_max=5*cm)
        elementos_classificacao_p2.append(logo_classificacao_p2)
        elementos_classificacao_p2.append(Spacer(1, 0.2*cm))
    
    # Cria tabela de classificação (46-90)
    tabela_classificacao_p2 = criar_tabela_classificacao(times, 46, 90, "CLASSIFICAÇÃO - BRASILEIRÃO 2026 (Pontos 46-90)")
    elementos_classificacao_p2.append(tabela_classificacao_p2)
    
    # Gera o PDF da segunda página de classificação
    doc_classificacao_p2.build(elementos_classificacao_p2)
    
    # Agora mescla os PDFs
    try:
        from PyPDF2 import PdfMerger
        merger = PdfMerger()
        merger.append(nome_arquivo)
        merger.append(nome_arquivo.replace('.pdf', '_class_p1_temp.pdf'))
        merger.append(nome_arquivo.replace('.pdf', '_class_p2_temp.pdf'))
        merger.write(nome_arquivo)
        merger.close()
        # Remove os arquivos temporários
        os.remove(nome_arquivo.replace('.pdf', '_class_p1_temp.pdf'))
        os.remove(nome_arquivo.replace('.pdf', '_class_p2_temp.pdf'))
        print(f"PDF gerado com sucesso: {nome_arquivo}")
    except ImportError:
        # Se PyPDF2 não estiver instalado, apenas avisa
        print(f"PDF das rodadas gerado: {nome_arquivo}")
        print(f"PDF da classificação P1 (1-45): {nome_arquivo.replace('.pdf', '_class_p1_temp.pdf')}")
        print(f"PDF da classificação P2 (46-90): {nome_arquivo.replace('.pdf', '_class_p2_temp.pdf')}")
        print("Para mesclar os PDFs, instale PyPDF2: pip install PyPDF2")
    except Exception as e:
        print(f"Erro ao mesclar PDFs: {e}")
        print(f"PDF das rodadas: {nome_arquivo}")
        print(f"PDF da classificação P1 (1-45): {nome_arquivo.replace('.pdf', '_class_p1_temp.pdf')}")
        print(f"PDF da classificação P2 (46-90): {nome_arquivo.replace('.pdf', '_class_p2_temp.pdf')}")


def carregar_jogos_de_arquivo(arquivo="jogos_brasileirao.json"):
    """Carrega jogos de um arquivo JSON"""
    if os.path.exists(arquivo):
        with open(arquivo, 'r', encoding='utf-8') as f:
            return json.load(f)
    return None


def salvar_jogos_exemplo(arquivo="jogos_brasileirao.json"):
    """Salva os jogos de exemplo em um arquivo JSON"""
    # Cria estrutura vazia para 38 rodadas
    jogos_exemplo = {str(i): [] for i in range(1, 39)}
    with open(arquivo, 'w', encoding='utf-8') as f:
        json.dump(jogos_exemplo, f, ensure_ascii=False, indent=2)
    print(f"Arquivo de exemplo criado: {arquivo}")
    print("Preencha o arquivo com os jogos do Brasileirão 2026 no formato:")
    print('  ["Time Casa", "Time Visitante", "DD/MM/AAAA", "HH:MM"]')


if __name__ == "__main__":
    # Tenta carregar jogos de arquivo JSON
    jogos = carregar_jogos_de_arquivo()
    
    if jogos is None:
        print("Arquivo jogos_brasileirao.json não encontrado.")
        print("Criando arquivo de exemplo...")
        salvar_jogos_exemplo()
        jogos = JOGOS_BRASILEIRAO_2026
    
    # Converte chaves de string para int se necessário
    if jogos and isinstance(list(jogos.keys())[0], str):
        jogos = {int(k): v for k, v in jogos.items()}
    
    # Gera o PDF
    gerar_pdf(jogos, "brasileirao_2026.pdf")
    print("\nPara editar os jogos, modifique o arquivo jogos_brasileirao.json e execute o script novamente.")
