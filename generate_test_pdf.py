from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_JUSTIFY, TA_CENTER

def create_sample_paper(filename):
    doc = SimpleDocTemplate(filename, pagesize=letter)
    styles = getSampleStyleSheet()
    
    # Custom Styles
    title_style = ParagraphStyle(
        'TitleStyle',
        parent=styles['Heading1'],
        fontSize=18,
        alignment=TA_CENTER,
        spaceAfter=20
    )
    
    section_style = ParagraphStyle(
        'SectionStyle',
        parent=styles['Heading2'],
        fontSize=14,
        spaceBefore=15,
        spaceAfter=10,
        color='#1a365d'
    )
    
    body_style = ParagraphStyle(
        'BodyStyle',
        parent=styles['Normal'],
        fontSize=11,
        leading=14,
        alignment=TA_JUSTIFY,
        spaceAfter=10
    )

    content = []

    # Title
    content.append(Paragraph("Deep Learning Approaches for Automated Quality Evaluation of Academic Literature", title_style))
    content.append(Paragraph("Authors: Dr. AI Assistant, Jane Doe, John Smith", body_style))
    content.append(Spacer(1, 20))

    # Abstract
    content.append(Paragraph("Abstract", section_style))
    content.append(Paragraph(
        "This paper investigates the efficacy of Natural Language Processing (NLP) models in determining the quality of research papers. "
        "We propose a multi-dimensional scoring matrix that evaluates readability, structural integrity, and citation authority. "
        "Our results indicate a strong correlation between heuristic-based scores and peer-review outcomes, achieving an accuracy of 85% in classification.",
        body_style
    ))

    # Introduction
    content.append(Paragraph("1. Introduction", section_style))
    content.append(Paragraph(
        "The exponential growth of academic publishing has created a significant challenge for researchers to identify high-quality literature. "
        "Manual peer review remains the gold standard but is time-consuming and prone to human bias. "
        "Automated systems offer a scalable alternative to provide preliminary assessments of document quality.",
        body_style
    ))

    # Methodology
    content.append(Paragraph("2. Methodology", section_style))
    content.append(Paragraph(
        "Our methodology involves three primary phases: text preprocessing, feature extraction, and weighted aggregation. "
        "We utilize the Flesch Reading Ease algorithm for linguistic complexity and the Semantic Scholar API for citation metrics. "
        "Structural analysis is performed by identifying key section headers such as Methodology and Conclusion.",
        body_style
    ))

    # Results
    content.append(Paragraph("3. Results and Discussion", section_style))
    content.append(Paragraph(
        "We analyzed a dataset of 500 papers across various disciplines. The findings suggest that papers with higher citation counts "
        "tend to have a more neutral sentiment and a richer vocabulary. Readability scores were found to be inversely proportional to the "
        "technical depth of the abstract, which is consistent with previous findings in the literature.",
        body_style
    ))

    # Conclusion
    content.append(Paragraph("4. Conclusion", section_style))
    content.append(Paragraph(
        "In conclusion, automated quality evaluation is a viable tool for assisting researchers. Future work will focus on integrating "
        "graph-based citation analysis to further refine the authority scores.",
        body_style
    ))

    # Build PDF
    doc.build(content)
    print(f"Sample research paper created: {filename}")

if __name__ == "__main__":
    create_sample_paper("sample_research_paper.pdf")
