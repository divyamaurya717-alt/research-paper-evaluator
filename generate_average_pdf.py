from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet

def create_average_paper(filename):
    doc = SimpleDocTemplate(filename, pagesize=letter)
    styles = getSampleStyleSheet()
    
    content = []
    content.append(Paragraph("A Basic Study on Computing", styles['Title']))
    content.append(Spacer(1, 12))
    
    content.append(Paragraph("Abstract", styles['Heading2']))
    content.append(Paragraph("This study looks at computers. We use machines to do work. It is an average study with basic info.", styles['Normal']))
    
    content.append(Paragraph("Introduction", styles['Heading2']))
    content.append(Paragraph("Computing has been around for a long time. People use it every day. This paper will explain some basics about how hardware works with software.", styles['Normal']))
    
    content.append(Paragraph("Conclusion", styles['Heading2']))
    content.append(Paragraph("In conclusion, computers are useful for many things in our society.", styles['Normal']))
    
    doc.build(content)
    print(f"Average quality paper created: {filename}")

if __name__ == "__main__":
    create_average_paper("average_quality_test.pdf")
