from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from scanner.scanner import scan_website
from scoring.scoring import calculate_trust_score
from reports.reporter import generate_report
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.platypus import ListFlowable, ListItem
from reportlab.platypus import Spacer
from io import BytesIO
from fastapi.responses import StreamingResponse

app = FastAPI(title="TrustLens")

# 🔥 CORS MUST COME RIGHT AFTER app creation
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://127.0.0.1:5500", "http://localhost:5500"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def root():
    return {"message": "TrustLens is live 🚀"}

@app.get("/scan")
def scan(url: str):
    scan_result = scan_website(url)
    score = calculate_trust_score(scan_result)
    report = generate_report(scan_result, score)

    return {
        "scan": scan_result,
        "trust_score": score,
        "report": report
    }

@app.post("/export-pdf")
def export_pdf(report: dict):

    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer)
    elements = []

    styles = getSampleStyleSheet()

    elements.append(Paragraph("TrustLens Security Assessment Report", styles["Title"]))
    elements.append(Spacer(1, 0.3 * inch))

    elements.append(Paragraph(f"Trust Score: {report['score']}/100", styles["Heading2"]))
    elements.append(Spacer(1, 0.2 * inch))

    elements.append(Paragraph(f"Summary: {report['summary']}", styles["Normal"]))
    elements.append(Spacer(1, 0.3 * inch))

    elements.append(Paragraph("Identified Issues:", styles["Heading3"]))

    for issue in report["issues"]:
        elements.append(Spacer(1, 0.2 * inch))
        elements.append(Paragraph(f"{issue['id']} - {issue['title']} ({issue['severity']})", styles["Normal"]))
        elements.append(Paragraph(f"Description: {issue['description']}", styles["Normal"]))
        elements.append(Paragraph(f"Recommendation: {issue['recommendation']}", styles["Normal"]))

    elements.append(Spacer(1, 0.3 * inch))
    elements.append(Paragraph(f"Assessment Time: {report['timestamp']}", styles["Normal"]))

    doc.build(elements)
    buffer.seek(0)

    return StreamingResponse(buffer, media_type="application/pdf",
                             headers={"Content-Disposition": "attachment; filename=trustlens_report.pdf"})

