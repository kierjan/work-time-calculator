from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.colors import HexColor
import io


class PDFGenerator:
    def __init__(self):
        self.styles = getSampleStyleSheet()
        
        # Custom styles
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=24,
            textColor=HexColor('#1a1a1a'),
            spaceAfter=30,
            alignment=TA_CENTER
        ))
        
        self.styles.add(ParagraphStyle(
            name='SectionHeader',
            parent=self.styles['Heading2'],
            fontSize=16,
            textColor=HexColor('#2c5282'),
            spaceAfter=12,
            spaceBefore=20
        ))
        
        self.styles.add(ParagraphStyle(
            name='BodyText',
            parent=self.styles['Normal'],
            fontSize=11,
            leading=16,
            alignment=TA_LEFT
        ))
    
    def generate_evidence_package(self, chargeback_data: dict, order_data: dict, 
                                   evidence_letter: str, analysis: dict) -> bytes:
        """Generate a comprehensive evidence package PDF"""
        
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(
            buffer,
            pagesize=letter,
            rightMargin=72,
            leftMargin=72,
            topMargin=72,
            bottomMargin=72
        )
        
        story = []
        
        # Title
        story.append(Paragraph("Chargeback Evidence Package", self.styles['CustomTitle']))
        story.append(Spacer(1, 12))
        
        # Case Information
        story.append(Paragraph("Case Information", self.styles['SectionHeader']))
        case_info = [
            f"<b>Chargeback ID:</b> {chargeback_data.get('chargeback_id', 'N/A')}",
            f"<b>Order ID:</b> {chargeback_data.get('order_id', 'N/A')}",
            f"<b>Amount:</b> ${chargeback_data.get('amount', 0):.2f} {chargeback_data.get('currency', 'USD')}",
            f"<b>Reason:</b> {chargeback_data.get('reason', 'Not specified')}",
            f"<b>Win Probability:</b> {analysis.get('win_probability', 0):.0f}%"
        ]
        
        for info in case_info:
            story.append(Paragraph(info, self.styles['BodyText']))
            story.append(Spacer(1, 6))
        
        # AI Analysis
        story.append(Paragraph("AI Analysis", self.styles['SectionHeader']))
        story.append(Paragraph(analysis.get('analysis', 'No analysis available'), self.styles['BodyText']))
        story.append(Spacer(1, 12))
        
        # Recommended Evidence
        story.append(Paragraph("Recommended Evidence Collected", self.styles['SectionHeader']))
        for i, evidence in enumerate(analysis.get('recommended_evidence', []), 1):
            story.append(Paragraph(f"{i}. {evidence}", self.styles['BodyText']))
        story.append(Spacer(1, 20))
        
        # Evidence Letter
        story.append(Paragraph("Evidence Letter", self.styles['SectionHeader']))
        # Split letter into paragraphs
        paragraphs = evidence_letter.split('\n\n')
        for para in paragraphs:
            if para.strip():
                story.append(Paragraph(para.strip(), self.styles['BodyText']))
                story.append(Spacer(1, 12))
        
        # Order Details
        story.append(Paragraph("Order Details", self.styles['SectionHeader']))
        if order_data:
            order_details = [
                f"<b>Customer Email:</b> {order_data.get('customer_email', 'N/A')}",
                f"<b>Order Date:</b> {order_data.get('created_at', 'N/A')}",
                f"<b>Shipping Address:</b> {order_data.get('shipping_address', 'N/A')}",
                f"<b>IP Address:</b> {order_data.get('ip_address', 'N/A')}",
                f"<b>Fulfillment Status:</b> {order_data.get('fulfillment_status', 'N/A')}"
            ]
            for detail in order_details:
                story.append(Paragraph(detail, self.styles['BodyText']))
                story.append(Spacer(1, 6))
        
        # Footer note
        story.append(Spacer(1, 30))
        story.append(Paragraph(
            "<i>This evidence package was generated automatically by Chargeback Defender AI. "
            "All information is compiled from your Shopify store data and analyzed using advanced AI.</i>",
            self.styles['BodyText']
        ))
        
        # Build PDF
        doc.build(story)
        
        # Get PDF bytes
        pdf_bytes = buffer.getvalue()
        buffer.close()
        
        return pdf_bytes
    
    def generate_summary_report(self, chargebacks: list) -> bytes:
        """Generate a summary report of multiple chargebacks"""
        
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(
            buffer,
            pagesize=letter,
            rightMargin=72,
            leftMargin=72,
            topMargin=72,
            bottomMargin=72
        )
        
        story = []
        
        # Title
        story.append(Paragraph("Chargeback Summary Report", self.styles['CustomTitle']))
        story.append(Spacer(1, 20))
        
        # Statistics
        total_amount = sum(cb.get('amount', 0) for cb in chargebacks)
        won_count = len([cb for cb in chargebacks if cb.get('status') == 'won'])
        pending_count = len([cb for cb in chargebacks if cb.get('status') in ['new', 'processing']])
        
        stats = [
            f"<b>Total Chargebacks:</b> {len(chargebacks)}",
            f"<b>Total Amount:</b> ${total_amount:.2f}",
            f"<b>Won:</b> {won_count}",
            f"<b>Pending:</b> {pending_count}",
            f"<b>Win Rate:</b> {(won_count/len(chargebacks)*100) if chargebacks else 0:.1f}%"
        ]
        
        story.append(Paragraph("Overview", self.styles['SectionHeader']))
        for stat in stats:
            story.append(Paragraph(stat, self.styles['BodyText']))
            story.append(Spacer(1, 6))
        
        # Recent Chargebacks
        story.append(Paragraph("Recent Cases", self.styles['SectionHeader']))
        for cb in chargebacks[:10]:  # Show last 10
            story.append(Paragraph(
                f"<b>{cb.get('chargeback_id')}</b> - ${cb.get('amount', 0):.2f} - {cb.get('status', 'unknown')}",
                self.styles['BodyText']
            ))
            story.append(Spacer(1, 6))
        
        doc.build(story)
        
        pdf_bytes = buffer.getvalue()
        buffer.close()
        
        return pdf_bytes


pdf_generator = PDFGenerator()
