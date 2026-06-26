from openai import OpenAI
from config import settings
import json


class AIService:
    def __init__(self):
        self.client = OpenAI(api_key=settings.OPENAI_API_KEY) if settings.OPENAI_API_KEY else None
    
    def analyze_chargeback(self, order_data: dict, chargeback_reason: str) -> dict:
        """Analyze a chargeback and provide win probability and strategy"""
        if not self.client:
            return {
                "win_probability": 0.5,
                "analysis": "OpenAI API key not configured",
                "recommended_evidence": []
            }
        
        prompt = f"""
        Analyze this chargeback case and provide:
        1. Win probability (0-100)
        2. Brief analysis of the situation
        3. List of recommended evidence to collect
        
        Order Data:
        {json.dumps(order_data, indent=2)}
        
        Chargeback Reason: {chargeback_reason}
        
        Respond in JSON format with keys: win_probability, analysis, recommended_evidence
        """
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-4-turbo-preview",
                messages=[
                    {"role": "system", "content": "You are an expert in payment disputes and chargeback resolution."},
                    {"role": "user", "content": prompt}
                ],
                response_format={"type": "json_object"},
                temperature=0.3
            )
            
            result = json.loads(response.choices[0].message.content)
            return {
                "win_probability": float(result.get("win_probability", 50)),
                "analysis": result.get("analysis", ""),
                "recommended_evidence": result.get("recommended_evidence", [])
            }
        except Exception as e:
            return {
                "win_probability": 0.5,
                "analysis": f"Error analyzing chargeback: {str(e)}",
                "recommended_evidence": []
            }
    
    def generate_evidence_letter(self, order_data: dict, chargeback_reason: str, analysis: dict) -> str:
        """Generate a compelling evidence letter for the chargeback dispute"""
        if not self.client:
            return "OpenAI API key not configured"
        
        prompt = f"""
        Write a professional, compelling evidence letter for a chargeback dispute.
        
        Order Details:
        {json.dumps(order_data, indent=2)}
        
        Chargeback Reason: {chargeback_reason}
        
        Analysis: {analysis.get('analysis', '')}
        
        The letter should:
        1. Be concise and professional
        2. Address the specific chargeback reason
        3. Highlight key evidence points
        4. Be formatted for submission to payment processors
        """
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-4-turbo-preview",
                messages=[
                    {"role": "system", "content": "You are a professional writer specializing in payment dispute documentation."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.5
            )
            
            return response.choices[0].message.content
        except Exception as e:
            return f"Error generating letter: {str(e)}"
    
    def summarize_customer_communication(self, messages: list) -> str:
        """Summarize customer communication history"""
        if not self.client:
            return "OpenAI API key not configured"
        
        prompt = f"""
        Summarize this customer communication history in 2-3 sentences, highlighting:
        1. Customer satisfaction level
        2. Any issues raised
        3. Resolution attempts
        
        Communication History:
        {json.dumps(messages, indent=2)}
        """
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-4-turbo-preview",
                messages=[
                    {"role": "system", "content": "You are an expert at analyzing customer communications."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3
            )
            
            return response.choices[0].message.content
        except Exception as e:
            return f"Error summarizing: {str(e)}"


ai_service = AIService()
