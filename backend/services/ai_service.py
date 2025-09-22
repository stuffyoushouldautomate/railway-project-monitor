import os
import json
import logging
from typing import Dict, List, Any, Optional
from datetime import datetime
import openai
import google.generativeai as genai
import anthropic
from dataclasses import dataclass

logger = logging.getLogger(__name__)

@dataclass
class AIProvider:
    name: str
    client: Any
    model: str
    enabled: bool = False

class AIService:
    def __init__(self):
        self.providers = {
            "openai": AIProvider(
                name="OpenAI",
                client=None,
                model="gpt-4-turbo-preview"
            ),
            "google": AIProvider(
                name="Google Gemini",
                client=None,
                model="gemini-pro"
            ),
            "anthropic": AIProvider(
                name="Anthropic Claude",
                client=None,
                model="claude-3-sonnet-20240229"
            )
        }
        self._initialize_providers()
    
    def _initialize_providers(self):
        """Initialize AI providers based on available API keys"""
        # OpenAI
        if os.getenv("OPENAI_API_KEY"):
            openai.api_key = os.getenv("OPENAI_API_KEY")
            self.providers["openai"].client = openai
            self.providers["openai"].enabled = True
            logger.info("OpenAI provider initialized")
        
        # Google Gemini
        if os.getenv("GOOGLE_API_KEY"):
            genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))
            self.providers["google"].client = genai.GenerativeModel(self.providers["google"].model)
            self.providers["google"].enabled = True
            logger.info("Google Gemini provider initialized")
        
        # Anthropic Claude
        if os.getenv("ANTHROPIC_API_KEY"):
            self.providers["anthropic"].client = anthropic.Anthropic(
                api_key=os.getenv("ANTHROPIC_API_KEY")
            )
            self.providers["anthropic"].enabled = True
            logger.info("Anthropic Claude provider initialized")
    
    def get_available_providers(self) -> List[str]:
        """Get list of available AI providers"""
        return [name for name, provider in self.providers.items() if provider.enabled]
    
    async def generate_insight(
        self,
        project_id: str,
        data_type: str,
        data: Dict[str, Any],
        analysis_type: str = "comprehensive"
    ) -> Dict[str, Any]:
        """Generate AI-powered insights from project data"""
        provider = self._get_best_provider()
        if not provider:
            raise Exception("No AI providers available")
        
        prompt = self._build_insight_prompt(project_id, data_type, data, analysis_type)
        
        try:
            if provider.name == "OpenAI":
                response = await self._generate_openai_insight(prompt)
            elif provider.name == "Google Gemini":
                response = await self._generate_gemini_insight(prompt)
            elif provider.name == "Anthropic Claude":
                response = await self._generate_claude_insight(prompt)
            else:
                raise Exception(f"Unknown provider: {provider.name}")
            
            return self._parse_insight_response(response)
        except Exception as e:
            logger.error(f"Error generating insight with {provider.name}: {str(e)}")
            raise
    
    async def generate_deployment_recommendations(
        self,
        analysis: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Generate deployment recommendations based on project analysis"""
        provider = self._get_best_provider()
        if not provider:
            raise Exception("No AI providers available")
        
        prompt = self._build_deployment_prompt(analysis)
        
        try:
            if provider.name == "OpenAI":
                response = await self._generate_openai_insight(prompt)
            elif provider.name == "Google Gemini":
                response = await self._generate_gemini_insight(prompt)
            elif provider.name == "Anthropic Claude":
                response = await self._generate_claude_insight(prompt)
            else:
                raise Exception(f"Unknown provider: {provider.name}")
            
            return self._parse_deployment_response(response)
        except Exception as e:
            logger.error(f"Error generating deployment recommendations: {str(e)}")
            raise
    
    async def analyze_logs(
        self,
        logs: List[str],
        project_context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Analyze application logs for issues and insights"""
        provider = self._get_best_provider()
        if not provider:
            raise Exception("No AI providers available")
        
        prompt = self._build_log_analysis_prompt(logs, project_context)
        
        try:
            if provider.name == "OpenAI":
                response = await self._generate_openai_insight(prompt)
            elif provider.name == "Google Gemini":
                response = await self._generate_gemini_insight(prompt)
            elif provider.name == "Anthropic Claude":
                response = await self._generate_claude_insight(prompt)
            else:
                raise Exception(f"Unknown provider: {provider.name}")
            
            return self._parse_log_analysis_response(response)
        except Exception as e:
            logger.error(f"Error analyzing logs: {str(e)}")
            raise
    
    def _get_best_provider(self) -> Optional[AIProvider]:
        """Get the best available AI provider"""
        # Priority order: OpenAI > Claude > Gemini
        for provider_name in ["openai", "anthropic", "google"]:
            if self.providers[provider_name].enabled:
                return self.providers[provider_name]
        return None
    
    def _build_insight_prompt(
        self,
        project_id: str,
        data_type: str,
        data: Dict[str, Any],
        analysis_type: str
    ) -> str:
        """Build prompt for insight generation"""
        return f"""
You are an expert DevOps engineer and AI assistant specializing in Railway deployments and monitoring.

Project ID: {project_id}
Data Type: {data_type}
Analysis Type: {analysis_type}

Data to analyze:
{json.dumps(data, indent=2)}

Please provide a comprehensive analysis in the following JSON format:
{{
    "title": "Brief, actionable title",
    "content": "Detailed analysis and explanation",
    "type": "success|warning|error|info",
    "confidence": 0.0-1.0,
    "action_items": ["action1", "action2"],
    "requires_followup": true/false,
    "followup_delay": "time in minutes",
    "business_impact": "High|Medium|Low",
    "technical_complexity": "High|Medium|Low"
}}

Focus on:
1. Identifying potential issues or optimizations
2. Providing actionable recommendations
3. Explaining the business impact
4. Suggesting next steps
"""
    
    def _build_deployment_prompt(self, analysis: Dict[str, Any]) -> str:
        """Build prompt for deployment recommendations"""
        return f"""
You are an expert DevOps engineer helping with Railway deployments.

Project Analysis:
{json.dumps(analysis, indent=2)}

Please provide deployment recommendations in the following JSON format:
{{
    "status": "ready|needs_config|has_issues",
    "issues": ["issue1", "issue2"],
    "recommendations": ["rec1", "rec2"],
    "environment_variables": {{"VAR1": "value1", "VAR2": "value2"}},
    "deployment_steps": ["step1", "step2"],
    "estimated_time": "X minutes",
    "risk_level": "Low|Medium|High"
}}

Focus on:
1. Identifying missing configurations
2. Providing step-by-step deployment guidance
3. Highlighting potential risks
4. Suggesting environment variable configurations
"""
    
    def _build_log_analysis_prompt(
        self,
        logs: List[str],
        project_context: Dict[str, Any]
    ) -> str:
        """Build prompt for log analysis"""
        recent_logs = "\n".join(logs[-100:])  # Last 100 log entries
        
        return f"""
You are an expert at analyzing application logs and identifying issues.

Project Context:
{json.dumps(project_context, indent=2)}

Recent Logs:
{recent_logs}

Please analyze these logs and provide insights in the following JSON format:
{{
    "summary": "Brief summary of log activity",
    "issues": ["issue1", "issue2"],
    "patterns": ["pattern1", "pattern2"],
    "recommendations": ["rec1", "rec2"],
    "severity": "Low|Medium|High|Critical",
    "performance_metrics": {{"avg_response_time": 0, "error_rate": 0}},
    "business_impact": "High|Medium|Low"
}}

Focus on:
1. Error patterns and frequency
2. Performance issues
3. Security concerns
4. Resource usage patterns
5. User behavior insights
"""
    
    async def _generate_openai_insight(self, prompt: str) -> str:
        """Generate insight using OpenAI"""
        response = await self.providers["openai"].client.ChatCompletion.acreate(
            model=self.providers["openai"].model,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3,
            max_tokens=2000
        )
        return response.choices[0].message.content
    
    async def _generate_gemini_insight(self, prompt: str) -> str:
        """Generate insight using Google Gemini"""
        response = await self.providers["google"].client.generate_content_async(prompt)
        return response.text
    
    async def _generate_claude_insight(self, prompt: str) -> str:
        """Generate insight using Anthropic Claude"""
        response = await self.providers["anthropic"].client.messages.create(
            model=self.providers["anthropic"].model,
            max_tokens=2000,
            temperature=0.3,
            messages=[{"role": "user", "content": prompt}]
        )
        return response.content[0].text
    
    def _parse_insight_response(self, response: str) -> Dict[str, Any]:
        """Parse AI response into structured format"""
        try:
            # Try to extract JSON from response
            json_start = response.find('{')
            json_end = response.rfind('}') + 1
            if json_start != -1 and json_end != -1:
                json_str = response[json_start:json_end]
                return json.loads(json_str)
            else:
                # Fallback if no JSON found
                return {
                    "title": "AI Analysis",
                    "content": response,
                    "type": "info",
                    "confidence": 0.7,
                    "action_items": [],
                    "requires_followup": False
                }
        except json.JSONDecodeError:
            logger.warning("Failed to parse AI response as JSON, using fallback")
            return {
                "title": "AI Analysis",
                "content": response,
                "type": "info",
                "confidence": 0.7,
                "action_items": [],
                "requires_followup": False
            }
    
    def _parse_deployment_response(self, response: str) -> Dict[str, Any]:
        """Parse deployment recommendations response"""
        return self._parse_insight_response(response)
    
    def _parse_log_analysis_response(self, response: str) -> Dict[str, Any]:
        """Parse log analysis response"""
        return self._parse_insight_response(response)
