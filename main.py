"""
Quran App Multi-Agent AI System - Month 1 Implementation
A beginner-level implementation with core features a new developer would build.
"""

import asyncio
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

from core.supervisor import QuranAppSupervisor

def main():
    """Main entry point for the Quran App."""
    # Initialize the supervisor
    supervisor = QuranAppSupervisor()
    
    # Interactive loop
    while True:
        try:
            user_input = input("Ask me anything Islamic (or 'quit' to exit): ")
            
            if user_input.lower() in ['quit', 'exit', 'bye']:
                break
            
            # Process user request through multi-agent system
            response = supervisor.process_request(user_input)
            print(f"{response}")
            
        except KeyboardInterrupt:
            break
        except EOFError:
            # Handle EOF when input is piped (e.g., echo "text" | python main.py)
            print("\nGoodbye! Thank you for using the Islamic AI Assistant.")
            break
        except Exception as e:
            print(f"Error: {e}")

if __name__ == "__main__":
    main()
