#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script para gerar PDF com jogos do Paulistão 2026
2 rodadas por página para impressão
"""

from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm, mm
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak, Image, KeepTogether
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.pdfgen import canvas
from datetime import datetime
import json
import os

# Dados de exemplo - substitua pelos dados reais do Paulistão 2026
# Formato: {rodada: [(time_casa, time_visitante, data, horario, local), ...]}
# Mapeamento de nomes dos times para nomes de arquivos de escudos
MAPEAMENTO_ESCUDOS = {
    "Corinthians": "corinthians",
    "Palmeiras": "palmeiras",
    "São Paulo": "sao_paulo",
    "Santos": "santos",
    "Ponte Preta": "ponte_preta",
    "Bragantino": "bragantino",
    "Red Bull Bragantino": "bragantino",
    "EC Noroeste": "noroeste",
    "Noroeste": "noroeste",
    "Mirassol": "mirassol",
    "Guarani": "guarani",
    "Primavera": "primavera",
    "EC Primavera": "primavera",
    "Portuguesa": "portuguesa",
    "Botafogo SP": "botafogo_sp",
    "Botafogo-SP": "botafogo_sp",
    "Velo Clube": "velo_clube",
    "Capivariano": "capivariano",
    "Novorizontino": "novorizontino",
    "Gremio Novorizontino": "novorizontino",
    "São Bernardo": "sao_bernardo",
}

JOGOS_PAULISTAO_2026 = {
    1: [
        ("Corinthians", "Palmeiras", "11/01/2026", "16:00"),
        ("São Paulo", "Santos", "11/01/2026", "18:30"),
        ("Ponte Preta", "Guarani", "12/01/2026", "16:00"),
        ("Red Bull Bragantino", "Novorizontino", "12/01/2026", "18:30"),
    ],
    2: [
        ("Palmeiras", "São Paulo", "18/01/2026", "16:00"),
        ("Santos", "Corinthians", "18/01/2026", "18:30"),
        ("Guarani", "Red Bull Bragantino", "19/01/2026", "16:00"),
        ("Novorizontino", "Ponte Preta", "19/01/2026", "18:30"),
    ],
}


def carregar_logo_paulistao(largura_max=8*cm):
    """Carrega o logo do Paulistão da pasta escudos"""
    pasta_escudos = "escudos"
    extensoes = ['.png', '.jpg', '.jpeg', '.gif']
    nomes_possiveis = ['logo_paulistao_2026', 'logo_paulistao', 'paulistao', 'paulistão', 'logo_paulistão']
    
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
        MAPEAMENTO_ESCUDOS.get(time_nome, time_nome.lower().replace(" ", "_")),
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
    """Formata data e hora no estilo da imagem"""
    # Converte "10/01/2026" para "Sáb., 10/01"
    try:
        dia_semana = {
            0: 'Dom.', 1: 'Seg.', 2: 'Ter.', 3: 'Qua.', 
            4: 'Qui.', 5: 'Sex.', 6: 'Sáb.'
        }
        dia, mes, ano = data_str.split('/')
        dt = datetime(int(ano), int(mes), int(dia))
        dia_nome = dia_semana[dt.weekday()]
        data_formatada = f"{dia_nome}, {dia}/{mes}"
    except:
        data_formatada = data_str
    
    return f"{data_formatada}\n{horario_str}"


def criar_card_jogo(casa, visitante, data, horario, largura_card):
    """Cria um card individual para um jogo no formato da imagem"""
    estilos = getSampleStyleSheet()
    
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
    
    # Estilo do card - tom de cinza claro para economizar tinta
    cor_fundo = colors.HexColor('#F5F5F5')  # Cinza muito claro
    cor_borda = colors.HexColor('#888888')  # Borda cinza clara
    estilo_card = TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), cor_fundo),
        ('VALIGN', (0, 0), (0, 1), 'TOP'),  # Times alinhados ao topo
        ('VALIGN', (1, 0), (1, 0), 'TOP'),  # Data/hora alinhada ao topo
        ('ALIGN', (1, 0), (1, 0), 'LEFT'),  # Data/hora à esquerda
        ('LEFTPADDING', (0, 0), (-1, -1), 5),  # Padding reduzido
        ('RIGHTPADDING', (0, 0), (-1, -1), 5),
        ('TOPPADDING', (0, 0), (-1, -1), 4),  # Padding reduzido
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        # Borda externa para separar os jogos
        ('BOX', (0, 0), (-1, -1), 1, cor_borda),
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


def criar_tabela_classificacao(times):
    """Cria uma tabela de classificação com escudo e nome do time + 24 colunas vazias"""
    estilos = getSampleStyleSheet()
    
    # Título da tabela
    estilo_titulo = ParagraphStyle(
        'TituloClassificacao',
        parent=estilos['Normal'],
        fontSize=16,
        textColor=colors.black,
        fontName='Helvetica-Bold',
        alignment=TA_CENTER
    )
    titulo = Paragraph("CLASSIFICAÇÃO - PAULISTÃO 2026", estilo_titulo)
    
    # Cabeçalho da tabela
    estilo_cabecalho = ParagraphStyle(
        'CabecalhoClassificacao',
        parent=estilos['Normal'],
        fontSize=9,
        textColor=colors.black,
        fontName='Helvetica-Bold',
        alignment=TA_CENTER
    )
    
    # Cria cabeçalho com Time e 24 colunas numeradas
    largura_pagina = A4[0] - 2*cm
    largura_time = 4*cm
    largura_restante = largura_pagina - largura_time
    largura_coluna_vazia = largura_restante / 24  # Divide o espaço restante em 24 colunas
    
    # Cabeçalho: Time + números de 1 a 24
    cabecalho = ["Time"] + [str(i) for i in range(1, 25)]  # 1 a 24
    
    dados_tabela = [cabecalho]
    
    # Adiciona cada time com seu escudo e 24 células vazias
    for time in times:
        celula_time = criar_celula_time(time, tamanho_escudo=0.5*cm, cor_texto=colors.black)
        linha = [celula_time] + [""] * 24  # 24 células vazias
        dados_tabela.append(linha)
    
    # Cria a tabela com todas as colunas
    col_widths = [largura_time] + [largura_coluna_vazia] * 24
    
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
        ('FONTSIZE', (0, 0), (0, 0), 10),     # Time maior
        ('FONTSIZE', (1, 0), (-1, 0), 8),     # Números menores
        ('BOTTOMPADDING', (0, 0), (-1, 0), 6),
        ('TOPPADDING', (0, 0), (-1, 0), 6),
        
        # Linhas dos times
        ('BACKGROUND', (0, 1), (-1, -1), cor_fundo),
        ('BOTTOMPADDING', (0, 1), (-1, -1), 4),
        ('TOPPADDING', (0, 1), (-1, -1), 4),
        ('LEFTPADDING', (0, 1), (-1, -1), 4),
        ('RIGHTPADDING', (0, 1), (-1, -1), 4),
        
        # Bordas
        ('BOX', (0, 0), (-1, -1), 1, colors.HexColor('#888888')),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#CCCCCC')),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        
        # Alternância de cores nas linhas
        ('ROWBACKGROUNDS', (1, 1), (-1, -1), [colors.white, cor_fundo]),
    ])
    
    tabela.setStyle(estilo)
    
    return KeepTogether([titulo, Spacer(1, 0.5*cm), tabela])


def criar_tabela_rodada(rodada_num, jogos_rodada):
    """Cria uma tabela formatada para uma rodada com 2 jogos por linha"""
    estilos = getSampleStyleSheet()
    estilo_titulo = ParagraphStyle(
        'TituloRodada',
        parent=estilos['Normal'],
        fontSize=14,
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
        ('RIGHTPADDING', (0, 0), (0, -1), 0.2*cm),  # Espaço reduzido à direita
        ('LEFTPADDING', (1, 0), (1, -1), 0.2*cm),  # Espaço reduzido à esquerda
        ('RIGHTPADDING', (1, 0), (1, -1), 0),  # Sem padding direito no segundo card
        ('TOPPADDING', (0, 0), (-1, -1), 0.15*cm),  # Espaço acima reduzido
        ('BOTTOMPADDING', (0, 0), (-1, -1), 0.15*cm),  # Espaço abaixo reduzido
    ])
    
    tabela_principal.setStyle(estilo_principal)
    
    # Envolve com título da rodada - espaçamento reduzido
    titulo_rodada = Paragraph(f"Rodada {rodada_num} de 8", estilo_titulo)
    
    return KeepTogether([titulo_rodada, Spacer(1, 0.3*cm), tabela_principal])


class PDFComFundoClaro(SimpleDocTemplate):
    """Classe customizada - fundo branco para economizar tinta"""
    def onFirstPage(self, canvas, doc):
        pass  # Fundo branco padrão
    
    def onLaterPages(self, canvas, doc):
        pass  # Fundo branco padrão


def gerar_pdf(jogos, nome_arquivo="paulistao_2026.pdf"):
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
    
    # Carrega o logo do Paulistão
    logo_paulistao = carregar_logo_paulistao(largura_max=8*cm)
    
    # Agrupa rodadas de 2 em 2
    rodadas = sorted(jogos.keys())
    rodadas_por_pagina = 2
    
    for i in range(0, len(rodadas), rodadas_por_pagina):
        # Adiciona o logo no início de cada página (apenas uma vez)
        if logo_paulistao:
            elementos.append(logo_paulistao)
            elementos.append(Spacer(1, 0.4*cm))
        else:
            # Se não tiver logo, adiciona título
            estilos = getSampleStyleSheet()
            estilo_titulo = ParagraphStyle(
                'TituloPrincipal',
                parent=estilos['Heading1'],
                fontSize=18,
                textColor=colors.black,
                fontName='Helvetica-Bold',
                alignment=TA_CENTER
            )
            titulo = Paragraph("PAULISTÃO 2026", estilo_titulo)
            elementos.append(titulo)
            elementos.append(Spacer(1, 0.4*cm))
        
        # Adiciona as rodadas da página
        rodadas_pagina = rodadas[i:i+rodadas_por_pagina]
        
        for rodada_num in rodadas_pagina:
            tabela_rodada = criar_tabela_rodada(rodada_num, jogos[rodada_num])
            elementos.append(tabela_rodada)
            elementos.append(Spacer(1, 0.6*cm))  # Espaçamento reduzido entre rodadas
        
        # Adiciona quebra de página (exceto na última página)
        if i + rodadas_por_pagina < len(rodadas):
            elementos.append(PageBreak())
    
    # Adiciona tabela de classificação na última página
    elementos.append(PageBreak())
    
    # Adiciona logo na página de classificação
    if logo_paulistao:
        elementos.append(logo_paulistao)
        elementos.append(Spacer(1, 0.4*cm))
    
    # Extrai todos os times únicos e cria tabela de classificação
    times = extrair_times_unicos(jogos)
    tabela_classificacao = criar_tabela_classificacao(times)
    elementos.append(tabela_classificacao)
    
    # Gera o PDF
    doc.build(elementos)
    print(f"PDF gerado com sucesso: {nome_arquivo}")


def carregar_jogos_de_arquivo(arquivo="jogos_paulistao.json"):
    """Carrega jogos de um arquivo JSON"""
    if os.path.exists(arquivo):
        with open(arquivo, 'r', encoding='utf-8') as f:
            return json.load(f)
    return None


def salvar_jogos_exemplo(arquivo="jogos_paulistao.json"):
    """Salva os jogos de exemplo em um arquivo JSON"""
    with open(arquivo, 'w', encoding='utf-8') as f:
        json.dump(JOGOS_PAULISTAO_2026, f, ensure_ascii=False, indent=2)
    print(f"Arquivo de exemplo criado: {arquivo}")


if __name__ == "__main__":
    # Tenta carregar jogos de arquivo JSON
    jogos = carregar_jogos_de_arquivo()
    
    if jogos is None:
        print("Arquivo jogos_paulistao.json não encontrado.")
        print("Usando dados de exemplo. Criando arquivo de exemplo...")
        salvar_jogos_exemplo()
        jogos = JOGOS_PAULISTAO_2026
    
    # Converte chaves de string para int se necessário
    if jogos and isinstance(list(jogos.keys())[0], str):
        jogos = {int(k): v for k, v in jogos.items()}
    
    # Gera o PDF
    gerar_pdf(jogos, "paulistao_2026.pdf")
    print("\nPara editar os jogos, modifique o arquivo jogos_paulistao.json e execute o script novamente.")

