from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet

def create_poor_paper(filename):
    doc = SimpleDocTemplate(filename, pagesize=letter)
    styles = getSampleStyleSheet()
    
    content = []
    content.append(Paragraph("A Very Short Paper", styles['Title']))
    content.append(Spacer(1, 12))
    content.append(Paragraph("This is a test. This paper is too short. It has no citations. It has no methodology. It is just a few sentences to see if the system detects poor quality. Technology is good. AI is cool. Science is fun.", styles['Normal']))
    
    doc.build(content)
    print(f"Poor quality paper created: {filename}")

if __name__ == "__main__":
    create_poor_paper("poor_quality_test.pdf")
