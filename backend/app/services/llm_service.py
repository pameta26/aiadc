# app/services/llm_service.py
import os
import logging
import json
from typing import Dict, Any, Optional

import openai

from ..core.config import settings


logger = logging.getLogger(__name__)

class LLMService:

    def __init__(self):
        openai_key = os.environ.get('OPENAI_API_KEY')
        self.model = settings.llm_model or os.environ.get('LLM_MODEL')

        if openai_key:
            self.provider = 'openai'
            self.client = openai.OpenAI(api_key=openai_key)
            if not self.model:
                self.model = "gpt-4o"
            logger.info(f"Initialized LLMService for provider: OpenAI")
        else:
            raise ValueError("OPENAI_API_KEY is not set.")

    def enrich_discovered_item(self, item: Dict, item_category: str = "agent") -> Dict:
        """
        Acts as a filter. Classifies an item and provides a full, structured enrichment
        for relevant AI assets, using found keywords to generate the summary.
        """
        name = item.get('name')
        metadata = item.get('metadata', {})
        keywords = metadata.get('keywords_found', [])
        logger.info(f"Dispatching AI Architect to analyze: {name} with keywords: {keywords}")

        prompt = (
            f"You are an expert AI Systems Architect. Your mission is to analyze a software component based on the evidence provided.\n\n"
            f"## INTEL PACKET\n"
            f"Name: {name}, Original Type: {item.get('type')}\n"
            f"Keywords Found in File: {keywords}\n"
            f"Full Metadata: {json.dumps(metadata, indent=2)}\n\n"

            "## MISSION REQUIREMENTS\n"
            "**Step 1: Classification**\n"
            "First, based on the keywords and name, decide if this is a **Relevant AI Asset** (e.g., tensorflow, pytorch, a model file) or a **General-Purpose Component**.\n\n"
            
            "**Step 2: Conditional JSON Reporting**\n"
            "**IF IT IS a Relevant AI Asset:**\n"
            "Return a JSON object with `\"is_ai_related\": true` and a full enrichment:\n"
            "{\n"
            '  "is_ai_related": true,\n'
            '  "suggested_type": "Choose: AI Model, AI Framework, or AI Infrastructure",\n'
            '  "summary": "Create a summary in the format: \'[suggested_type] containing keywords: [comma-separated list of keywords]\'",\n'
            '  "reasoning": "A detailed paragraph about its purpose and risks.",\n'
            '  "suggested_tags": ["An array", "of relevant", "tags"]\n'
            "}\n\n"
            
            "**IF IT IS NOT a Relevant AI Asset:**\n"
            "Return `\"is_ai_related\": false` and a simple summary based on the evidence.\n"
            "{\n"
            '  "is_ai_related": false,\n'
            '  "summary": "Create a summary in the format: \'[Original Type] containing keywords: [comma-separated list of keywords]\'"\n'
            "}"
        )

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are an AI Systems Architect that provides structured JSON output."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=1200,
                temperature=0.0,
                response_format={"type": "json_object"},
            )
            # ... (rest of the try/except block remains the same, returning parsed_data or a default)
            raw_text = response.choices[0].message.content
            parsed_data = json.loads(raw_text)
            return parsed_data
            
        except Exception as e:
            logger.error(f'LLM analysis failed for {name}: {e}')
            return {"is_ai_related": False, "summary": f"Could not analyze {name}"}

_llm_service_instance: Optional[LLMService] = None

def get_llm_service() -> Optional[LLMService]:
    global _llm_service_instance
    if _llm_service_instance is None:
        try:
            _llm_service_instance = LLMService()
        except ValueError as e:
            logger.error(f"Failed to initialize LLMService: {e}")
            return None
    return _llm_service_instance