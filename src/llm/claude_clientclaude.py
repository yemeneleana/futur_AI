"""
Anthropic Claude API client
"""
import os
from typing import Dict, Optional
import anthropic
from dotenv import load_dotenv
import json

# Load environment variables
load_dotenv()


class ClaudeClient:
    """
    Wrapper for Anthropic Claude API
    """
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize Claude client
        
        Args:
            api_key: Anthropic API key (if None, loads from environment)
        """
        self.api_key = api_key or os.getenv("ANTHROPIC_API_KEY")
        
        if not self.api_key:
            raise ValueError(
                "ANTHROPIC_API_KEY not found. "
                "Set it in .env file or pass as argument."
            )
        
        self.client = anthropic.Anthropic(api_key=self.api_key)
        self.model = "claude-sonnet-4-20250514"
    
    def generate(
        self,
        prompt: str,
        system: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 2000
    ) -> str:
        """
        Generate text response from Claude
        
        Args:
            prompt: User prompt
            system: System message for context
            temperature: Sampling temperature (0-1)
            max_tokens: Maximum response length
        
        Returns:
            Generated text
        """
        try:
            message = self.client.messages.create(
                model=self.model,
                max_tokens=max_tokens,
                temperature=temperature,
                system=system if system else "You are a helpful medical AI assistant.",
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )
            
            return message.content[0].text
        
        except Exception as e:
            print(f"Error calling Claude API: {e}")
            raise
    
    def generate_structured(
        self,
        prompt: str,
        system: Optional[str] = None,
        temperature: float = 0.3
    ) -> Dict:
        """
        Generate structured JSON response
        
        Args:
            prompt: User prompt (should request JSON output)
            system: System message
            temperature: Lower temperature for more consistent JSON
        
        Returns:
            Parsed JSON dictionary
        """
        full_prompt = f"""{prompt}

IMPORTANT: Return ONLY valid JSON with no additional text, explanation, or markdown formatting.
Do not wrap the JSON in code blocks or add any prefix/suffix."""
        
        response = self.generate(
            full_prompt,
            system=system,
            temperature=temperature,
            max_tokens=3000
        )
        
        # Clean response
        cleaned = response.strip()
        
        # Remove markdown code blocks if present
        if cleaned.startswith("```"):
            lines = cleaned.split('\n')
            # Remove first and last lines (``` markers)
            cleaned = '\n'.join(lines[1:-1])
            # Remove 'json' language identifier if present
            if cleaned.startswith("json"):
                cleaned = cleaned[4:].strip()
        
        try:
            return json.loads(cleaned)
        except json.JSONDecodeError as e:
            print(f"Failed to parse JSON response: {e}")
            print(f"Response was: {cleaned[:200]}...")
            raise


# Test the client
if __name__ == "__main__":
    print("Testing Claude API connection...")
    
    client = ClaudeClient()
    
    # Test simple generation
    response = client.generate(
        "Say 'Hello! API is working.' in one sentence.",
        system="You are a helpful assistant."
    )
    print(f" Simple test: {response}")
    
    # Test structured generation
    structured = client.generate_structured(
        """Extract information from this text and return as JSON:
        "John is 45 years old and has diabetes."
        
        Return format: {"name": "...", "age": ..., "condition": "..."}""",
        system="You are a data extraction assistant."
    )
    print(f" Structured test: {structured}")
    
    print("\n Claude API is working correctly!")