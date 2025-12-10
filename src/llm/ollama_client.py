"""
Ollama LLM client for local models
"""
import requests
import json
from typing import Dict, Optional


class OllamaClient:
    """
    Wrapper for Ollama local LLM API
    """
    
    def __init__(
        self, 
        model: str = "llama3.2:3b",
        base_url: str = "http://localhost:11434"
    ):
        """
        Initialize Ollama client
        
        Args:
            model: Ollama model name (e.g., "llama3.2:3b", "mistral:7b")
            base_url: Ollama API base URL
        """
        self.model = model
        self.base_url = base_url
        self.api_url = f"{base_url}/api/generate"
        
        # Test connection
        self._test_connection()
    
    def _test_connection(self):
        """Test if Ollama is running"""
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=5)
            if response.status_code == 200:
                available_models = [m['name'] for m in response.json().get('models', [])]
                if self.model not in available_models:
                    print(f"⚠️  Model '{self.model}' not found.")
                    print(f"Available models: {', '.join(available_models)}")
                    print(f"\nTo download: ollama pull {self.model}")
                    raise ValueError(f"Model {self.model} not available")
                print(f"✅ Connected to Ollama - using model: {self.model}")
            else:
                raise ConnectionError("Ollama is not responding")
        except requests.exceptions.ConnectionError:
            raise ConnectionError(
                "Could not connect to Ollama. "
                "Make sure Ollama is running:\n"
                "  Windows/Mac: Should run automatically\n"
                "  Linux: Run 'ollama serve' in a terminal"
            )
    
    def generate(
        self,
        prompt: str,
        system: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 2000
    ) -> str:
        """
        Generate text response from Ollama
        
        Args:
            prompt: User prompt
            system: System message for context
            temperature: Sampling temperature (0-1)
            max_tokens: Maximum response length
        
        Returns:
            Generated text
        """
        # Combine system message and prompt
        full_prompt = prompt
        if system:
            full_prompt = f"{system}\n\n{prompt}"
        
        payload = {
            "model": self.model,
            "prompt": full_prompt,
            "stream": False,
            "options": {
                "temperature": temperature,
                "num_predict": max_tokens,
            }
        }
        
        try:
            response = requests.post(
                self.api_url,
                json=payload,
                timeout=120  # 2 minute timeout for longer responses
            )
            response.raise_for_status()
            
            result = response.json()
            return result.get('response', '').strip()
        
        except requests.exceptions.Timeout:
            raise TimeoutError(
                f"Ollama request timed out. Try a smaller model or reduce max_tokens."
            )
        except requests.exceptions.RequestException as e:
            raise RuntimeError(f"Ollama API error: {e}")
    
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

CRITICAL: Return ONLY valid JSON with no additional text, explanation, or markdown formatting.
Do not wrap the JSON in code blocks (no ```json or ```).
Do not add any prefix, suffix, or explanation.
Start your response with {{ and end with }}.
"""
        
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
            # Find first { and last }
            start_idx = 0
            end_idx = len(lines)
            
            for i, line in enumerate(lines):
                if '{' in line and start_idx == 0:
                    start_idx = i
                if '}' in line:
                    end_idx = i + 1
            
            cleaned = '\n'.join(lines[start_idx:end_idx])
        
        # Remove any remaining markdown
        cleaned = cleaned.replace('```json', '').replace('```', '').strip()
        
        # Find JSON content between first { and last }
        try:
            start = cleaned.index('{')
            end = cleaned.rindex('}') + 1
            cleaned = cleaned[start:end]
        except ValueError:
            pass  # No braces found, proceed with cleaning
        
        try:
            return json.loads(cleaned)
        except json.JSONDecodeError as e:
            print(f"❌ Failed to parse JSON response")
            print(f"Error: {e}")
            print(f"Response preview: {cleaned[:500]}...")
            
            # Try to extract JSON more aggressively
            try:
                # Look for JSON between braces
                import re
                json_match = re.search(r'\{.*\}', cleaned, re.DOTALL)
                if json_match:
                    return json.loads(json_match.group())
            except:
                pass
            
            raise ValueError(f"Could not parse JSON from response: {e}")
    
    def list_models(self) -> list:
        """List available models"""
        try:
            response = requests.get(f"{self.base_url}/api/tags")
            response.raise_for_status()
            models = response.json().get('models', [])
            return [m['name'] for m in models]
        except Exception as e:
            print(f"Error listing models: {e}")
            return []


# Test the client
if __name__ == "__main__":
    print("Testing Ollama connection...")
    
    try:
        # Initialize client
        client = OllamaClient(model="llama3.2:3b")
        
        # List available models
        print(f"\n📋 Available models: {', '.join(client.list_models())}")
        
        # Test simple generation
        print("\n🧪 Test 1: Simple generation")
        response = client.generate(
            "Say 'Hello! Ollama is working.' in one sentence.",
            system="You are a helpful assistant."
        )
        print(f"✅ Response: {response}")
        
        # Test structured generation
        print("\n🧪 Test 2: Structured JSON generation")
        structured = client.generate_structured(
            """Extract information from this text and return as JSON:
            "John is 45 years old and has diabetes."
            
            Return format: {"name": "...", "age": ..., "condition": "..."}""",
            system="You are a data extraction assistant."
        )
        print(f"✅ Structured response: {structured}")
        
        print("\n🎉 Ollama is working correctly!")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("\nTroubleshooting:")
        print("1. Make sure Ollama is installed: ollama --version")
        print("2. Make sure Ollama is running (should start automatically)")
        print("3. Download a model: ollama pull llama3.2:3b")
        print("4. Test manually: ollama run llama3.2:3b 'hello'")