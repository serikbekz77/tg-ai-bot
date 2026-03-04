"""
Grok-3 API client for LLM interactions.
Handles profile generation and message generation.
"""
import os
import json
import logging
from typing import Dict, Any, Optional, List, Tuple

import requests
from dotenv import load_dotenv

from bot.config.prompts import (
    SYSTEM_PROMPT,
    format_profile_prompt,
    format_message_prompt,
    format_response_prompt
)

load_dotenv()

logger = logging.getLogger(__name__)


class LLMClient:
    """
    Client for interacting with Grok-3 API.
    Provides methods for profile generation and message generation.
    """
    
    def __init__(self):
        self.api_key = os.getenv("GROK_API_KEY")
        self.api_url = os.getenv("GROK_API_URL", "https://api.x.ai/v1/chat/completions")
        self.model = "grok-3-latest"  # Grok-3 model identifier
        
        if not self.api_key:
            logger.warning("GROK_API_KEY not set - LLM calls will fail")
    
    def _make_request(
        self, 
        messages: List[Dict[str, str]], 
        temperature: float = 0.8,
        max_tokens: int = 500
    ) -> Optional[str]:
        """
        Make a request to the Grok API.
        
        Args:
            messages: List of message dicts with 'role' and 'content'
            temperature: Creativity parameter (0-1)
            max_tokens: Maximum response length
        
        Returns:
            Response text or None on failure
        """
        if not self.api_key:
            logger.error("Cannot make LLM request - API key not configured")
            return None
        
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens
        }
        
        try:
            response = requests.post(
                self.api_url,
                headers=headers,
                json=payload,
                timeout=30
            )
            response.raise_for_status()
            
            data = response.json()
            return data["choices"][0]["message"]["content"].strip()
            
        except requests.exceptions.Timeout:
            logger.error("LLM request timed out")
            return None
        except requests.exceptions.RequestException as e:
            logger.error(f"LLM request failed: {e}")
            return None
        except (KeyError, IndexError) as e:
            logger.error(f"Unexpected LLM response format: {e}")
            return None
    
    def generate_profile(self, answers: List[Tuple[str, str]]) -> Optional[Dict[str, Any]]:
        """
        Generate a user profile from onboarding answers.
        
        Args:
            answers: List of (question, answer) tuples
        
        Returns:
            Profile dict or None on failure
        """
        prompt = format_profile_prompt(answers)
        
        messages = [
            {"role": "system", "content": "You are a helpful assistant that creates personality profiles. Respond only with valid JSON."},
            {"role": "user", "content": prompt}
        ]
        
        response = self._make_request(messages, temperature=0.5, max_tokens=800)
        
        if not response:
            logger.error("Failed to generate profile - no response")
            return None
        
        try:
            # Clean response - sometimes LLM adds markdown code blocks
            cleaned = response.strip()
            if cleaned.startswith("```json"):
                cleaned = cleaned[7:]
            if cleaned.startswith("```"):
                cleaned = cleaned[3:]
            if cleaned.endswith("```"):
                cleaned = cleaned[:-3]
            cleaned = cleaned.strip()
            
            profile = json.loads(cleaned)
            
            # Validate required fields
            required_fields = ["personality_traits", "goals", "pain_points", "communication_tone"]
            for field in required_fields:
                if field not in profile:
                    logger.warning(f"Profile missing field: {field}")
                    profile[field] = [] if field != "communication_tone" else "friendly"
            
            return profile
            
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse profile JSON: {e}")
            logger.debug(f"Raw response: {response}")
            return None
    
    def generate_proactive_message(
        self, 
        profile: Dict[str, Any],
        message_type: str,
        day_number: int,
        time_context: str
    ) -> Optional[str]:
        """
        Generate a proactive message for a user.
        
        Args:
            profile: User's profile dict
            message_type: Type of message (e.g., "morning_greeting")
            day_number: Days since onboarding
            time_context: Time of day context
        
        Returns:
            Message text or None on failure
        """
        prompt = format_message_prompt(profile, message_type, day_number, time_context)
        
        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": prompt}
        ]
        
        response = self._make_request(messages, temperature=0.9, max_tokens=200)
        
        if not response:
            logger.error("Failed to generate proactive message")
            return None
        
        return response
    
    def generate_response(
        self,
        profile: Dict[str, Any],
        user_message: str,
        last_bot_message: Optional[str],
        days_known: int
    ) -> Optional[str]:
        """
        Generate a response to a user's message.
        
        Args:
            profile: User's profile dict
            user_message: What the user just said
            last_bot_message: Bot's previous message (if any)
            days_known: Days since onboarding
        
        Returns:
            Response text or None on failure
        """
        prompt = format_response_prompt(profile, user_message, last_bot_message, days_known)
        
        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": prompt}
        ]
        
        response = self._make_request(messages, temperature=0.85, max_tokens=200)
        
        if not response:
            logger.error("Failed to generate response")
            return None
        
        return response


# Singleton instance for convenience
_client: Optional[LLMClient] = None

def get_llm_client() -> LLMClient:
    """Get the singleton LLM client instance."""
    global _client
    if _client is None:
        _client = LLMClient()
    return _client


