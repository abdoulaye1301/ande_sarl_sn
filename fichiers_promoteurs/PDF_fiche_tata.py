from io import BytesIO
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
import os

#-----------Fiche de paie hebdomadaire----------------#
def pdf_paie_semaine(df, tata, jour_min, jour_max, mois_lettre, annee, mois_lettre_max, mois_num, mois_max):
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4,
                            rightMargin=2*cm, leftMargin=2*cm,
                            topMargin=2*cm, bottomMargin=2*cm)

    styles = getSampleStyleSheet()
    elements = []
    if mois_num != mois_max:
        texte_periode = f"DU {jour_min} {mois_lettre} AU {jour_max} {mois_lettre_max} {annee}"
    else:
        texte_periode = f"DU {jour_min} AU {jour_max} {mois_lettre} {annee}"
    logo_path = "logo_ande.jpeg"

    if os.path.exists(logo_path):
        logo = Image(logo_path, width=1.0*cm, height=1.0*cm)
    else:
        logo = Paragraph("", styles["Normal"])

    tata_text = Paragraph(f"<b>{tata}</b>", styles["Heading2"])

    header_table = Table(
        [[logo, tata_text]],
        colWidths=[13*cm, 3*cm]
    )

    header_table.setStyle([
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('ALIGN', (1,0), (1,0), 'LEFT'),
    ])

    elements.append(header_table)
    elements.append(Spacer(1, 5))

    style_titre = ParagraphStyle(
        name="TitrePerso",
        parent=styles["Title"],
        fontSize=10,
        leading=14,
        alignment=1
    )

    titre = Table(
        [[Paragraph(
            f"<b>ACTIVATION KAMLAC_PAIE SALAIRES FIXES {texte_periode}</b>",
            style_titre
        )]],
        colWidths=[16.6*cm]
    )

    titre.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor("#8DD883")),
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 6),
        ('TOPPADDING', (0,0), (-1,-1), 6),
    ]))

    elements.append(titre)
    elements.append(Spacer(0, 0))

    data = [["PRENOM & NOM", "JOURS TRAV","FIXE","COMMISION", "SIGNATURE"]]

    for _, row in df.iterrows():
        data.append([
            row["Nom"].upper(),
            row["Jours travaillés"],
            f"{int(row['Salaire']):,}".replace(",", " "),
            f"{int(row['Quantité vendue']):,}".replace(",", " "),
            ""
        ])

    table = Table(data, colWidths=[5*cm, 2.5*cm, 3.5*cm, 3*cm, 2.5*cm])

    table.setStyle(TableStyle([
        ('GRID', (0,0), (-1,-1), 1, colors.HexColor("#8DD883")),
        ('BOX', (0,0), (-1,-1), 2, colors.HexColor("#8DD883")),
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#D7F3CC")),
        ('TEXTCOLOR', (0,0), (-1,0), colors.black),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('BACKGROUND', (1,0), (1,0), colors.HexColor("#D7F3CC")),
        ('TEXTCOLOR', (1,0), (1,0), colors.black),
        ('ALIGN',(1,1),(-2,-1),'CENTER'),
        ('ALIGN',(0,0),(-1,0),'CENTER'),
        ('ALIGN',(0,-1),(0,-1),'CENTER'),
        ('BACKGROUND', (0,-1), (-1,-1), colors.HexColor("#D7F3CC")),
        ('TEXTCOLOR', (0,-1), (-1,-1), colors.black),
        ('FONTNAME', (0,-1), (-1,-1), 'Helvetica-Bold'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 8),
        ('TOPPADDING', (0,0), (-1,-1), 8),
    ]))

    elements.append(table)
    doc.build(elements)
    buffer.seek(0)
    return buffer

#---------Fiche de paie mensuelle----------------#
def pdf_paie_mensuelle(df, tata, jour_min, jour_max, mois_lettre, annee, mois_lettre_max, mois_num, mois_max):
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4,
                            rightMargin=2*cm, leftMargin=2*cm,
                            topMargin=2*cm, bottomMargin=2*cm)
    styles = getSampleStyleSheet()
    elements = []
    if mois_num != mois_max:
        texte_periode = f"DU {jour_min} {mois_lettre} AU {jour_max} {mois_lettre_max} {annee}"
    else:
        texte_periode = f"DU {jour_min} AU {jour_max} {mois_lettre} {annee}"
    logo_path = "logo_ande.jpeg"
    if os.path.exists(logo_path):
        logo = Image(logo_path, width=1.0*cm, height=1.0*cm)
    else:
        logo = Paragraph("", styles["Normal"])
    tata_text = Paragraph(f"<b>{tata}</b>", styles["Heading2"])
    header_table = Table(
        [[logo, tata_text]],
        colWidths=[13*cm, 3*cm]
    )
    header_table.setStyle([
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('ALIGN', (1,0), (1,0), 'LEFT'),
    ])
    elements.append(header_table)
    elements.append(Spacer(1, 5))
    style_titre = ParagraphStyle(
        name="TitrePerso",
        parent=styles["Title"],
        fontSize=12,
        leading=14,
        alignment=1
    )
    titre = Table(
        [[Paragraph(
            f"<b>ACTIVATION KAMLAC_PAIE SALAIRES FIXES {texte_periode}</b>",
            style_titre
        )]],
        colWidths=[18.6*cm]
    )
    titre.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor("#8DD883")),
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 6),
        ('TOPPADDING', (0,0), (-1,-1), 6),
    ]))
    elements.append(titre)
    elements.append(Spacer(0, 0))
    data = [["PRENOM & NOM", "JOURS TRAV","FIXE","COMMISION","NET A PAYER","SIGNATURE"]]
    for _, row in df.iterrows():
        data.append([
            row["Nom"].upper(),
            row["Jours travaillés"],
            f"{int(row['Salaire']):,}".replace(",", " "),
            f"{int(row['Quantité vendue']):,}".replace(",", " "),
            f"{int(row['NET A PAYER']):,}".replace(",", " "),
            ""
        ])
    table = Table(data, colWidths=[4*cm, 3*cm, 3*cm, 3*cm, 3*cm, 2.5*cm])
    table.setStyle(TableStyle([
        ('GRID', (0,0), (-1,-1), 1, colors.HexColor("#8DD883")),
        ('BOX', (0,0), (-1,-1), 2, colors.HexColor("#8DD883")),
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#D7F3CC")),
        ('TEXTCOLOR', (0,0), (-1,0), colors.black),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('BACKGROUND', (1,0), (1,0), colors.HexColor("#D7F3CC")),
        ('TEXTCOLOR', (1,0), (1,0), colors.black),
        ('ALIGN',(1,1),(-2,-1),'CENTER'),
        ('ALIGN',(0,0),(-1,0),'CENTER'),
        ('ALIGN',(0,-1),(0,-1),'CENTER'),
        ('BACKGROUND', (0,-1), (-1,-1), colors.HexColor("#D7F3CC")),
        ('TEXTCOLOR', (0,-1), (-1,-1), colors.black),
        ('FONTNAME', (0,-1), (-1,-1), 'Helvetica-Bold'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 8),
        ('TOPPADDING', (0,0), (-1,-1), 8),
    ]))
    elements.append(table)
    doc.build(elements)
    buffer.seek(0)
    return buffer


#-----------Fiche de vente hebdomadaire----------------#
def pdf_vente_semaine(df, tata, jour_min, jour_max, mois_lettre, annee, mois_lettre_max, mois_num, mois_max):
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4,
                            rightMargin=2*cm, leftMargin=2*cm,
                            topMargin=2*cm, bottomMargin=2*cm)

    styles = getSampleStyleSheet()
    elements = []
    if mois_num != mois_max:
        texte_periode = f"DU {jour_min} {mois_lettre} AU {jour_max} {mois_lettre_max} {annee}"
    else:
        texte_periode = f"DU {jour_min} AU {jour_max} {mois_lettre} {annee}"
    logo_path = ""

    if os.path.exists(logo_path):
        logo = Image(logo_path, width=1.0*cm, height=1.0*cm)
    else:
        logo = Paragraph("", styles["Normal"])

    tata_text = Paragraph(f"<b>{tata}</b>", styles["Heading2"])

    header_table = Table(
        [[logo, tata_text]],
        colWidths=[13*cm, 3*cm]
    )

    header_table.setStyle([
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('ALIGN', (1,0), (1,0), 'LEFT'),
    ])

    elements.append(header_table)
    elements.append(Spacer(1, 5))

    style_titre = ParagraphStyle(
        name="TitrePerso",
        parent=styles["Title"],
        fontSize=10,
        leading=14,
        alignment=1
    )

    titre = Table(
        [[Paragraph(
            f"<b>ACTIVATION KAMLAC VENTES {texte_periode}</b>",
            style_titre
        )]],
        colWidths=[17.6*cm]
    )

    titre.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor("#8DD883")),
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 6),
        ('TOPPADDING', (0,0), (-1,-1), 6),
    ]))

    elements.append(titre)
    elements.append(Spacer(0, 0))

    data = [["PRENOM & NOM", "JOURS TRAVAILLES","QUANTITE","OBJECTIF"]]

    for _, row in df.iterrows():
        data.append([
            row["Nom"].upper(),
            row["Jours travaillés"],
            f"{float(row['Quantité vendue']):,.2f}".replace(",", " "),
            f"{float(row['Objectif']):,.2f}".replace(",", " ")
        ])

    table = Table(data, colWidths=[6.5*cm, 5*cm, 3*cm, 3*cm])

    table.setStyle(TableStyle([
        ('GRID', (0,0), (-1,-1), 1, colors.HexColor("#8DD883")),
        ('BOX', (0,0), (-1,-1), 2, colors.HexColor("#8DD883")),
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#D7F3CC")),
        ('TEXTCOLOR', (0,0), (-1,0), colors.black),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('BACKGROUND', (1,0), (1,0), colors.HexColor("#D7F3CC")),
        ('TEXTCOLOR', (1,0), (1,0), colors.black),
        ('ALIGN',(1,1),(-1,-1),'CENTER'),
        ('ALIGN',(0,0),(-1,0),'CENTER'),
        ('ALIGN',(0,-1),(0,-1),'CENTER'),
        ('BACKGROUND', (0,-1), (-1,-1), colors.HexColor("#D7F3CC")),
        ('TEXTCOLOR', (0,-1), (-1,-1), colors.black),
        ('FONTNAME', (0,-1), (-1,-1), 'Helvetica-Bold'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 8),
        ('TOPPADDING', (0,0), (-1,-1), 8),
    ]))

    elements.append(table)
    doc.build(elements)
    buffer.seek(0)
    return buffer

#---------Fiche de vente mensuelle----------------#
def pdf_vente_mensuelle(df, tata, jour_min, jour_max, mois_lettre, annee, mois_lettre_max, mois_num, mois_max):
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4,
                            rightMargin=2*cm, leftMargin=2*cm,
                            topMargin=2*cm, bottomMargin=2*cm)

    styles = getSampleStyleSheet()
    elements = []
    if mois_num != mois_max:
        texte_periode = f"DU {jour_min} {mois_lettre} AU {jour_max} {mois_lettre_max} {annee}"
    else:
        texte_periode = f"DU {jour_min} AU {jour_max} {mois_lettre} {annee}"
    logo_path = ""

    if os.path.exists(logo_path):
        logo = Image(logo_path, width=1.0*cm, height=1.0*cm)
    else:
        logo = Paragraph("", styles["Normal"])

    tata_text = Paragraph(f"<b>{tata}</b>", styles["Heading2"])

    header_table = Table(
        [[logo, tata_text]],
        colWidths=[13*cm, 3*cm]
    )

    header_table.setStyle([
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('ALIGN', (1,0), (1,0), 'LEFT'),
    ])

    elements.append(header_table)
    elements.append(Spacer(1, 5))

    style_titre = ParagraphStyle(
        name="TitrePerso",
        parent=styles["Title"],
        fontSize=10,
        leading=14,
        alignment=1
    )

    titre = Table(
        [[Paragraph(
            f"<b>ACTIVATION KAMLAC VENTES {texte_periode}</b>",
            style_titre
        )]],
        colWidths=[17.6*cm]
    )

    titre.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor("#8DD883")),
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 6),
        ('TOPPADDING', (0,0), (-1,-1), 6),
    ]))

    elements.append(titre)
    elements.append(Spacer(0, 0))

    data = [["PRENOM & NOM", "JOURS TRAVAILLES","QUANTITE","OBJECTIF"]]

    for _, row in df.iterrows():
        data.append([
            row["Nom"].upper(),
            row["Jours travaillés"],
            f"{float(row['Quantité vendue']):,.2f}".replace(",", " "),
            f"{float(row['Objectif']):,.2f}".replace(",", " "),
        ])

    table = Table(data, colWidths=[6.5*cm,5*cm, 3*cm, 3*cm])

    table.setStyle(TableStyle([
        ('GRID', (0,0), (-1,-1), 1, colors.HexColor("#8DD883")),
        ('BOX', (0,0), (-1,-1), 2, colors.HexColor("#8DD883")),
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#D7F3CC")),
        ('TEXTCOLOR', (0,0), (-1,0), colors.black),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('BACKGROUND', (1,0), (1,0), colors.HexColor("#D7F3CC")),
        ('TEXTCOLOR', (1,0), (1,0), colors.black),
        ('ALIGN',(1,1),(-1,-1),'CENTER'),
        ('ALIGN',(0,0),(-1,0),'CENTER'),
        ('ALIGN',(0,-1),(0,-1),'CENTER'),
        ('BACKGROUND', (0,-1), (-1,-1), colors.HexColor("#D7F3CC")),
        ('TEXTCOLOR', (0,-1), (-1,-1), colors.black),
        ('FONTNAME', (0,-1), (-1,-1), 'Helvetica-Bold'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 8),
        ('TOPPADDING', (0,0), (-1,-1), 8),
    ]))

    elements.append(table)
    doc.build(elements)
    buffer.seek(0)
    return buffer