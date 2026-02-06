#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script para gerar PDF com calendário da F1 2026
"""

from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.units import cm, mm
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from datetime import datetime
import json
import os

# Mapeamento de países para nomes de arquivos de bandeiras na pasta flags
MAPEAMENTO_BANDEIRAS = {
    "Australia": "australia",
    "China": "china",
    "Japan": "japan",  # Se não existir, tentará japan.png
    "Bahrain": "bahrain",  # Se não existir, tentará bahrain.png
    "Saudi Arabia": "arabia-saudita",
    "United States": "usa",
    "Canada": "canada",
    "Monaco": "monaco",
    "Spain": "spain",
    "Austria": "austria",
    "Great Britain": "great-britain",
    "Belgium": "belgica",
    "Hungary": "hungria",
    "Netherlands": "paises-baixos",
    "Italy": "italy",
    "Azerbaijan": "azerbaijao",
    "Singapore": "cingapura",
    "Mexico": "mexico",
    "Brazil": "brazil",
    "Qatar": "catar",
    "United Arab Emirates": "abu-dhabi",
}

# Tradução de países para português
TRADUCAO_PAISES = {
    "Australia": "Austrália",
    "China": "China",
    "Japan": "Japão",
    "Bahrain": "Bahrein",
    "Saudi Arabia": "Arábia Saudita",
    "United States": "Estados Unidos",
    "Canada": "Canadá",
    "Monaco": "Mônaco",
    "Spain": "Espanha",
    "Austria": "Áustria",
    "Great Britain": "Reino Unido",
    "Belgium": "Bélgica",
    "Hungary": "Hungria",
    "Netherlands": "Holanda",
    "Italy": "Itália",
    "Azerbaijan": "Azerbaijão",
    "Singapore": "Singapura",
    "Mexico": "México",
    "Brazil": "Brasil",
    "Qatar": "Catar",
    "United Arab Emirates": "Emirados Árabes Unidos",
}


def carregar_logo_f1(largura_max=8*cm):
    """Carrega o logo da F1 da pasta logos"""
    pasta_logos = "logos"
    extensoes = ['.png', '.jpg', '.jpeg', '.gif']
    nomes_possiveis = ['logo_f1', 'f1_logo', 'formula1', 'formula_1']
    
    if os.path.exists(pasta_logos):
        for nome in nomes_possiveis:
            for ext in extensoes:
                caminho = os.path.join(pasta_logos, f"{nome}{ext}")
                if os.path.exists(caminho):
                    try:
                        img = Image(caminho)
                        ratio = img.imageWidth / img.imageHeight
                        altura = largura_max / ratio
                        img = Image(caminho, width=largura_max, height=altura)
                        img.hAlign = 'CENTER'
                        return img
                    except Exception as e:
                        print(f"Erro ao carregar logo: {e}")
                        pass
    
    return None


def formatar_data(data_str):
    """Formata data DD/MM/YYYY para formato F1 (ex: 06 - 08 MAR)"""
    try:
        dia_inicio, mes_inicio, ano = data_str.split('/')
        meses = {
            '01': 'JAN', '02': 'FEV', '03': 'MAR', '04': 'ABR',
            '05': 'MAI', '06': 'JUN', '07': 'JUL', '08': 'AGO',
            '09': 'SET', '10': 'OUT', '11': 'NOV', '12': 'DEZ'
        }
        return f"{dia_inicio} - {dia_inicio} {meses.get(mes_inicio, mes_inicio)}"
    except:
        return data_str

def formatar_data_range(data_inicio, data_fim):
    """Formata range de datas para formato F1 (ex: 06 - 08 MAR)"""
    try:
        dia_inicio, mes_inicio, ano = data_inicio.split('/')
        dia_fim, mes_fim, ano_fim = data_fim.split('/')
        meses = {
            '01': 'JAN', '02': 'FEV', '03': 'MAR', '04': 'ABR',
            '05': 'MAI', '06': 'JUN', '07': 'JUL', '08': 'AGO',
            '09': 'SET', '10': 'OUT', '11': 'NOV', '12': 'DEZ'
        }
        mes_abrev = meses.get(mes_inicio, mes_inicio)
        return f"{dia_inicio} - {dia_fim} {mes_abrev}"
    except:
        return f"{data_inicio} - {data_fim}"

def carregar_bandeira(pais):
    """Carrega bandeira do país da pasta flags em formato circular"""
    pasta_flags = "flags"
    nome_arquivo = MAPEAMENTO_BANDEIRAS.get(pais, pais.lower().replace(' ', '-'))
    extensoes = ['.png', '.jpg', '.jpeg', '.svg']
    
    def criar_bandeira_circular(caminho):
        """Cria uma imagem circular da bandeira usando Pillow se disponível"""
        try:
            from PIL import Image as PILImage, ImageDraw
            from reportlab.lib.utils import ImageReader
            import io
            
            # Carrega a imagem original
            pil_img = PILImage.open(caminho).convert('RGBA')
            
            # Redimensiona para tamanho quadrado (para ficar circular)
            tamanho = 60  # pixels
            pil_img = pil_img.resize((tamanho, tamanho), PILImage.Resampling.LANCZOS)
            
            # Cria máscara circular
            mask = PILImage.new('L', (tamanho, tamanho), 0)
            draw = ImageDraw.Draw(mask)
            draw.ellipse((0, 0, tamanho, tamanho), fill=255)
            
            # Aplica máscara
            output = PILImage.new('RGBA', (tamanho, tamanho), (0, 0, 0, 0))
            output.paste(pil_img, (0, 0))
            output.putalpha(mask)
            
            # Converte para bytes
            img_bytes = io.BytesIO()
            output.save(img_bytes, format='PNG')
            img_bytes.seek(0)
            
            # Retorna Image do reportlab (quadrado para parecer circular)
            return Image(ImageReader(img_bytes), width=0.6*cm, height=0.6*cm)
        except ImportError:
            # Se Pillow não estiver disponível, retorna imagem quadrada normal
            try:
                return Image(caminho, width=0.6*cm, height=0.6*cm)
            except:
                return None
        except Exception as e:
            # Se falhar, retorna imagem normal quadrada
            try:
                return Image(caminho, width=0.6*cm, height=0.6*cm)
            except:
                return None
    
    if os.path.exists(pasta_flags):
        for ext in extensoes:
            caminho = os.path.join(pasta_flags, f"{nome_arquivo}{ext}")
            if os.path.exists(caminho):
                return criar_bandeira_circular(caminho)
    
    # Se não encontrou, tenta variações do nome
    nome_alternativo = pais.lower().replace(' ', '-').replace('_', '-')
    for ext in extensoes:
        caminho = os.path.join(pasta_flags, f"{nome_alternativo}{ext}")
        if os.path.exists(caminho):
            return criar_bandeira_circular(caminho)
    
    return None


def criar_card_corrida(corrida, estilos):
    """Cria um card visual para uma corrida no estilo F1 oficial"""
    from reportlab.platypus import KeepTogether
    
    round_num = corrida.get('round', '')
    nome = corrida.get('nome', '')
    local = corrida.get('local', '')
    pais = corrida.get('pais', '')
    data_inicio = corrida.get('data_inicio', '')
    data_fim = corrida.get('data_fim', '')
    
    # Usa nome do país em inglês (como na imagem)
    # Ajustes especiais para alguns países
    if pais == "United Arab Emirates":
        pais_nome = "Abu Dhabi"
    else:
        pais_nome = pais
    
    # Formata datas no estilo F1
    data_formatada = formatar_data_range(data_inicio, data_fim)
    
    # Extrai nome completo da corrida
    nome_completo = nome.replace('FORMULA 1 ', '').replace('FORMULA 1', '').strip()
    
    # Cor de fundo escura estilo F1 (#15151e ou similar)
    cor_fundo_escuro = colors.HexColor('#15151e')  # Quase preto F1
    
    # Carrega bandeira se disponível
    bandeira = carregar_bandeira(pais)
    
    # Cria layout do card: 4 linhas x 2 colunas
    # Linha 1: ROUND X (esquerda) | vazio (direita)
    # Linha 2: Bandeira + País (esquerda) | vazio (direita)  
    # Linha 3: Nome completo corrida (esquerda) | vazio (direita)
    # Linha 4: Datas (esquerda) | Circuito gráfico (direita)
    
    # Linha 1: ROUND
    linha1_esq = Paragraph(f"ROUND {round_num}", estilos['RoundStyleF1'])
    linha1_dir = Spacer(1, 0.3*cm)
    
    # Linha 2: Bandeira + País
    if bandeira:
        linha2_esq = Table([[bandeira, Paragraph(f"<b>{pais_nome}</b>", estilos['PaisStyleF1'])]], 
                          colWidths=[0.7*cm, 4.3*cm])
        linha2_esq.setStyle(TableStyle([
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('LEFTPADDING', (0, 0), (-1, -1), 0),
            ('RIGHTPADDING', (0, 0), (-1, -1), 0),
            ('TOPPADDING', (0, 0), (-1, -1), 2),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 2),
        ]))
    else:
        linha2_esq = Paragraph(f"<b>{pais_nome}</b>", estilos['PaisStyleF1'])
    linha2_dir = Spacer(1, 0.5*cm)
    
    # Linha 3: Nome completo (menor para não sobrepor datas)
    linha3_esq = Paragraph(nome_completo, estilos['NomeCorridaStyleF1'])
    linha3_dir = Spacer(1, 0.3*cm)
    
    # Linha 4: Datas (esquerda) e espaço para circuito (direita)
    linha4_esq = Paragraph(f"<b>{data_formatada}</b>", estilos['DataStyleF1'])
    linha4_dir = Spacer(3*cm, 2*cm)  # Espaço para gráfico de circuito
    
    # Monta tabela principal do card
    conteudo_card = [
        [linha1_esq, linha1_dir],
        [linha2_esq, linha2_dir],
        [linha3_esq, linha3_dir],
        [linha4_esq, linha4_dir],
    ]
    
    # Card compacto para paisagem - mais cards por linha
    # Ajustado para evitar sobreposição: nome GP menor e mais espaço para datas
    tabela = Table(conteudo_card, colWidths=[5.5*cm, 1*cm], rowHeights=[0.35*cm, 0.75*cm, 0.4*cm, 0.95*cm])
    tabela.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), cor_fundo_escuro),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.white),
        ('ALIGN', (0, 0), (0, -1), 'LEFT'),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('LEFTPADDING', (0, 0), (0, -1), 10),
        ('RIGHTPADDING', (0, 0), (0, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 7),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 7),
        ('VALIGN', (0, 2), (0, 2), 'TOP'),  # Nome GP no topo da linha
        ('VALIGN', (0, 3), (0, 3), 'BOTTOM'),  # Datas alinhadas embaixo
        ('VALIGN', (1, 3), (1, 3), 'BOTTOM'),   # Circuito alinhado embaixo
        ('LEFTPADDING', (1, 0), (1, -1), 0),
        ('RIGHTPADDING', (1, 0), (1, -1), 0),
    ]))
    
    return tabela


def criar_tabela_pre_season(testing, estilos):
    """Cria tabela para sessões de pré-temporada"""
    conteudo = [
        ['Tipo', 'Nome', 'Local', 'País', 'Data Início', 'Data Fim']
    ]
    
    for sessao in testing:
        conteudo.append([
            sessao.get('tipo', ''),
            sessao.get('nome', ''),
            sessao.get('local', ''),
            TRADUCAO_PAISES.get(sessao.get('pais', ''), sessao.get('pais', '')),
            formatar_data(sessao.get('data_inicio', '')),
            formatar_data(sessao.get('data_fim', ''))
        ])
    
    tabela = Table(conteudo, colWidths=[2*cm, 6*cm, 2.5*cm, 2.5*cm, 2*cm, 2*cm])
    tabela.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.darkblue),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 9),
        ('FONTSIZE', (0, 1), (-1, -1), 8),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey]),
    ]))
    
    return tabela


def gerar_pdf():
    """Gera o PDF com o calendário da F1 2026"""
    
    # Carrega dados
    with open('calendario_f1_2026.json', 'r', encoding='utf-8') as f:
        dados = json.load(f)
    
    # Cria documento PDF em modo paisagem com margens mínimas
    nome_arquivo = 'calendario_f1_2026.pdf'
    doc = SimpleDocTemplate(
        nome_arquivo,
        pagesize=landscape(A4),
        rightMargin=0.8*cm,
        leftMargin=0.8*cm,
        topMargin=1*cm,
        bottomMargin=0.8*cm
    )
    
    # Estilos
    estilos = getSampleStyleSheet()
    
    # Estilos customizados
    estilos.add(ParagraphStyle(
        name='TituloPrincipal',
        parent=estilos['Heading1'],
        fontSize=20,
        textColor=colors.darkred,
        spaceAfter=20,
        alignment=TA_CENTER,
        fontName='Helvetica-Bold'
    ))
    
    estilos.add(ParagraphStyle(
        name='TituloSecao',
        parent=estilos['Heading2'],
        fontSize=14,
        textColor=colors.darkblue,
        spaceAfter=12,
        spaceBefore=12,
        alignment=TA_CENTER,
        fontName='Helvetica-Bold'
    ))
    
    # Estilos F1 - identidade visual escura
    cor_fundo_escuro = colors.HexColor('#15151e')
    cor_texto_branco = colors.white
    cor_texto_cinza = colors.HexColor('#B0B0B0')
    
    estilos.add(ParagraphStyle(
        name='RoundStyleF1',
        parent=estilos['Normal'],
        fontSize=9,
        textColor=cor_texto_cinza,
        fontName='Helvetica',
        leading=12,
        leftIndent=0
    ))
    
    estilos.add(ParagraphStyle(
        name='PaisStyleF1',
        parent=estilos['Normal'],
        fontSize=15,
        textColor=cor_texto_branco,
        fontName='Helvetica-Bold',
        leading=18,
        leftIndent=0
    ))
    
    estilos.add(ParagraphStyle(
        name='NomeCorridaStyleF1',
        parent=estilos['Normal'],
        fontSize=5.5,
        textColor=cor_texto_branco,
        fontName='Helvetica',
        leading=8,
        leftIndent=0
    ))
    
    estilos.add(ParagraphStyle(
        name='DataStyleF1',
        parent=estilos['Normal'],
        fontSize=13,
        textColor=cor_texto_branco,
        fontName='Helvetica-Bold',
        leading=16,
        leftIndent=0
    ))
    
    # Estilos antigos mantidos para compatibilidade
    estilos.add(ParagraphStyle(
        name='RoundStyle',
        parent=estilos['RoundStyleF1']
    ))
    
    estilos.add(ParagraphStyle(
        name='NomeCorridaStyle',
        parent=estilos['NomeCorridaStyleF1']
    ))
    
    estilos.add(ParagraphStyle(
        name='LocalStyle',
        parent=estilos['Normal'],
        fontSize=9,
        textColor=colors.darkgrey
    ))
    
    estilos.add(ParagraphStyle(
        name='DataStyle',
        parent=estilos['DataStyleF1']
    ))
    
    # Conteúdo do PDF
    elementos = []
    
    # Logo F1 (se disponível)
    logo = carregar_logo_f1()
    if logo:
        elementos.append(logo)
        elementos.append(Spacer(1, 0.5*cm))
    
    # Título principal (estilo mais discreto para não competir com os cards)
    titulo_style = ParagraphStyle(
        name='TituloF1',
        parent=estilos['Normal'],
        fontSize=14,
        textColor=colors.black,
        fontName='Helvetica-Bold',
        alignment=TA_CENTER,
        spaceAfter=3
    )
    subtitulo_style = ParagraphStyle(
        name='SubtituloF1',
        parent=estilos['Normal'],
        fontSize=9,
        textColor=colors.darkgrey,
        alignment=TA_CENTER,
        spaceAfter=8
    )
    elementos.append(Paragraph("2026 FIA FORMULA ONE WORLD CHAMPIONSHIP™", titulo_style))
    elementos.append(Paragraph("Race Calendar", subtitulo_style))
    elementos.append(Spacer(1, 0.2*cm))
    
    corridas = dados.get('corridas', [])
    
    # Organiza corridas em grupos de 4 por linha (paisagem permite mais espaço)
    cards_por_linha = 4
    for i in range(0, len(corridas), cards_por_linha):
        linha_corridas = []
        
        # Adiciona cards da linha (até 4 cards)
        for j in range(cards_por_linha):
            if i + j < len(corridas):
                card = criar_card_corrida(corridas[i + j], estilos)
                linha_corridas.append(card)
            else:
                # Espaço vazio para manter alinhamento
                linha_corridas.append(Spacer(6.5*cm, 2.5*cm))
        
        # Cria tabela com 4 colunas (cards lado a lado) - paisagem permite mais
        largura_card = (landscape(A4)[0] - 2*0.8*cm - 3*0.3*cm) / cards_por_linha  # Largura disponível dividida por 4, menos espaçamentos
        tabela_linha = Table([[linha_corridas[0], linha_corridas[1], linha_corridas[2], linha_corridas[3]]], 
                             colWidths=[largura_card, largura_card, largura_card, largura_card])
        tabela_linha.setStyle(TableStyle([
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('LEFTPADDING', (0, 0), (0, -1), 0),
            ('RIGHTPADDING', (0, 0), (0, -1), 2),
            ('LEFTPADDING', (1, 0), (1, -1), 2),
            ('RIGHTPADDING', (1, 0), (1, -1), 2),
            ('LEFTPADDING', (2, 0), (2, -1), 2),
            ('RIGHTPADDING', (2, 0), (2, -1), 2),
            ('LEFTPADDING', (3, 0), (3, -1), 2),
            ('RIGHTPADDING', (3, 0), (3, -1), 0),
            ('TOPPADDING', (0, 0), (-1, -1), 0),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 0),
        ]))
        
        elementos.append(tabela_linha)
        elementos.append(Spacer(1, 0.2*cm))
        
        # Sem quebra de página - todas as corridas em 1 página
    
    # Gera PDF
    doc.build(elementos)
    print(f"PDF gerado com sucesso: {nome_arquivo}")
    print(f"Total de corridas: {len(corridas)}")


if __name__ == '__main__':
    gerar_pdf()
