import os
import uuid
from datetime import datetime
from pathlib import Path
from typing import List, Optional

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch, cm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT

from schemas.schemas import Entity, Clause, Recommendation
from config import settings


def create_styles():
    styles = getSampleStyleSheet()
    
    styles.add(ParagraphStyle(
        name='TitleCustom',
        parent=styles['Title'],
        fontSize=18,
        spaceAfter=30,
        alignment=TA_CENTER,
        textColor=colors.HexColor('#1a365d'),
    ))
    
    styles.add(ParagraphStyle(
        name='Heading1Custom',
        parent=styles['Heading1'],
        fontSize=14,
        spaceBefore=20,
        spaceAfter=10,
        textColor=colors.HexColor('#2c5282'),
    ))
    
    styles.add(ParagraphStyle(
        name='Heading2Custom',
        parent=styles['Heading2'],
        fontSize=12,
        spaceBefore=15,
        spaceAfter=8,
        textColor=colors.HexColor('#2b6cb0'),
    ))
    
    styles.add(ParagraphStyle(
        name='BodyCustom',
        parent=styles['Normal'],
        fontSize=10,
        spaceBefore=6,
        spaceAfter=6,
        alignment=TA_JUSTIFY,
    ))
    
    styles.add(ParagraphStyle(
        name='FooterCustom',
        parent=styles['Normal'],
        fontSize=8,
        textColor=colors.grey,
        alignment=TA_CENTER,
    ))
    
    return styles


def generate_pdf(
    doc_type: str,
    generated_text: str,
    entities: List[Entity],
    clauses: List[Clause],
    recommendations: List[Recommendation],
    original_text: str,
    custom_title: str = None
) -> str:
    filename = f"legal_doc_{uuid.uuid4().hex[:8]}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
    output_path = Path(settings.OUTPUT_DIR) / filename
    
    doc = SimpleDocTemplate(
        str(output_path),
        pagesize=A4,
        rightMargin=1*inch,
        leftMargin=1*inch,
        topMargin=1*inch,
        bottomMargin=1*inch,
    )
    
    styles = create_styles()
    story = []
    
    title = custom_title or f"Legal Document Analysis: {doc_type.replace('_', ' ').title()}"
    story.append(Paragraph(title, styles['TitleCustom']))
    story.append(Spacer(1, 20))
    
    story.append(Paragraph("Document Overview", styles['Heading1Custom']))
    story.append(Paragraph(
        f"<b>Document Type:</b> {doc_type.replace('_', ' ').title()}<br/>"
        f"<b>Generated:</b> {datetime.now().strftime('%B %d, %Y at %H:%M')}<br/>"
        f"<b>Original Length:</b> {len(original_text):,} characters",
        styles['BodyCustom']
    ))
    story.append(Spacer(1, 20))
    
    if entities:
        story.append(Paragraph("Extracted Entities", styles['Heading1Custom']))
        
        entity_groups = {}
        for entity in entities:
            if entity.label not in entity_groups:
                entity_groups[entity.label] = []
            entity_groups[entity.label].append(entity.text)
        
        entity_data = [["Entity Type", "Found Entities"]]
        for label, texts in entity_groups.items():
            unique_texts = list(set(texts))[:5]
            entity_data.append([label, ", ".join(unique_texts)])
        
        if len(entity_data) > 1:
            entity_table = Table(entity_data, colWidths=[1.5*inch, 4.5*inch])
            entity_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2c5282')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 9),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#f7fafc')),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#e2e8f0')),
                ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ]))
            story.append(entity_table)
            story.append(Spacer(1, 20))
    
    if clauses:
        story.append(Paragraph("Identified Clauses", styles['Heading1Custom']))
        
        for clause in clauses[:10]:
            importance_color = {
                'high': '#c53030',
                'medium': '#d69e2e',
                'low': '#38a169'
            }.get(clause.importance, '#718096')
            
            story.append(Paragraph(
                f"<font color='{importance_color}'>[{clause.importance.upper()}]</font> "
                f"<b>{clause.clause_type.replace('_', ' ').title()}</b>",
                styles['Heading2Custom']
            ))
            story.append(Paragraph(
                clause.text[:300] + ("..." if len(clause.text) > 300 else ""),
                styles['BodyCustom']
            ))
        
        story.append(Spacer(1, 20))
    
    if recommendations:
        story.append(Paragraph("Recommendations", styles['Heading1Custom']))
        
        for i, rec in enumerate(recommendations[:8], 1):
            priority_color = {
                'high': '#c53030',
                'medium': '#d69e2e',
                'low': '#38a169'
            }.get(rec.priority, '#718096')
            
            story.append(Paragraph(
                f"<font color='{priority_color}'>[{rec.priority.upper()}]</font> "
                f"<b>{rec.category.title()}:</b> {rec.suggestion}",
                styles['BodyCustom']
            ))
        
        story.append(Spacer(1, 20))
    
    story.append(Paragraph("Generated Analysis", styles['Heading1Custom']))
    
    paragraphs = generated_text.split('\n\n')
    for para in paragraphs:
        if para.strip():
            story.append(Paragraph(para.replace('\n', '<br/>'), styles['BodyCustom']))
    
    story.append(Spacer(1, 30))
    story.append(Paragraph(
        "Generated by Lexi Legal AI System | This document is for demonstration purposes only.",
        styles['FooterCustom']
    ))
    
    doc.build(story)
    
    return str(output_path)


async def generate_pdf_document(
    doc_type: str,
    generated_text: str,
    entities: List[Entity],
    clauses: List[Clause],
    recommendations: List[Recommendation],
    original_text: str,
    custom_title: str = None
) -> str:
    return generate_pdf(
        doc_type=doc_type,
        generated_text=generated_text,
        entities=entities,
        clauses=clauses,
        recommendations=recommendations,
        original_text=original_text,
        custom_title=custom_title
    )
