import threading
import subprocess
import time
from typing import Optional


class OllamaSetup:
    @staticmethod
    def run_ollama_serve():
        """Start Ollama server in background"""
        subprocess.Popen(["ollama", "serve"])

    @staticmethod
    def start_ollama_server(wait_time: int = 5):
        """Start Ollama server and wait for it to be ready"""
        thread = threading.Thread(target=OllamaSetup.run_ollama_serve)
        thread.start()
        time.sleep(wait_time)
        print(f"Ollama server started (waited {wait_time}s)")

    @staticmethod
    def pull_model(model_name: str):
        """Pull a specific Ollama model"""
        try:
            result = subprocess.run(
                ["ollama", "pull", model_name],
                capture_output=True,
                text=True,
                check=True
            )
            print(f"Successfully pulled model: {model_name}")
            return True
        except subprocess.CalledProcessError as e:
            print(f"Failed to pull model {model_name}: {e}")
            return False

    @staticmethod
    def test_model(model_name: str, test_prompt: str = "Hello, how are you?"):
        """Test if a model is working"""
        try:
            result = subprocess.run(
                ["ollama", "run", model_name, test_prompt],
                capture_output=True,
                text=True,
                check=True,
                timeout=30
            )
            print(f"Model {model_name} is working correctly")
            return True
        except (subprocess.CalledProcessError, subprocess.TimeoutExpired) as e:
            print(f"Model {model_name} test failed: {e}")
            return False