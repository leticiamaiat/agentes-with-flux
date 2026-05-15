"""
Script de Teste - Text-to-Speech

Testa a funcionalidade TTS isoladamente.
"""

import os
import sys
import requests
from pathlib import Path

# Configuração
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
TTS_API_URL = "https://api.openai.com/v1/audio/speech"

# Cores
class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    END = '\033[0m'

def test_tts(text: str, voice: str = "alloy", output_file: str = "test_output.mp3"):
    """
    Testa a API TTS da OpenAI.
    
    Args:
        text: Texto para converter em áudio
        voice: Voz a usar (alloy, echo, fable, onyx, nova, shimmer)
        output_file: Arquivo de saída
    """
    print(f"\n{Colors.BLUE}{'='*60}{Colors.END}")
    print(f"{Colors.BLUE}Teste de Text-to-Speech{Colors.END}")
    print(f"{Colors.BLUE}{'='*60}{Colors.END}\n")
    
    # Verificar API Key
    if not OPENAI_API_KEY:
        print(f"{Colors.RED}❌ OPENAI_API_KEY não configurada{Colors.END}")
        print(f"\n{Colors.YELLOW}Configure com:{Colors.END}")
        print(f"  Windows: $env:OPENAI_API_KEY='sk-...'")
        print(f"  Linux:   export OPENAI_API_KEY='sk-...'")
        return False
    
    print(f"{Colors.GREEN}✓{Colors.END} API Key configurada")
    print(f"  Voz: {Colors.YELLOW}{voice}{Colors.END}")
    print(f"  Texto: {Colors.YELLOW}{text[:50]}...{Colors.END}\n")
    
    try:
        print(f"⏳ Gerando áudio...")
        
        response = requests.post(
            TTS_API_URL,
            headers={
                "Authorization": f"Bearer {OPENAI_API_KEY}",
                "Content-Type": "application/json"
            },
            json={
                "model": "tts-1",
                "input": text,
                "voice": voice,
                "response_format": "mp3"
            },
            timeout=30
        )
        
        if response.status_code != 200:
            print(f"{Colors.RED}❌ Erro na API: {response.status_code}{Colors.END}")
            print(f"  Detalhes: {response.text}")
            return False
        
        # Salvar áudio
        audio_bytes = response.content
        output_path = Path(output_file)
        output_path.write_bytes(audio_bytes)
        
        print(f"{Colors.GREEN}✓{Colors.END} Áudio gerado com sucesso!")
        print(f"  Tamanho: {Colors.YELLOW}{len(audio_bytes):,}{Colors.END} bytes")
        print(f"  Arquivo: {Colors.YELLOW}{output_path.absolute()}{Colors.END}\n")
        
        print(f"{Colors.GREEN}🎧 Para ouvir:{Colors.END}")
        print(f"  Windows: start {output_file}")
        print(f"  Mac:     open {output_file}")
        print(f"  Linux:   xdg-open {output_file}\n")
        
        return True
        
    except Exception as e:
        print(f"{Colors.RED}❌ Erro: {e}{Colors.END}")
        return False


def test_all_voices():
    """Testa todas as vozes disponíveis."""
    voices = ["alloy", "echo", "fable", "onyx", "nova", "shimmer"]
    text = "Olá! Esta é uma demonstração da voz. Como você está?"
    
    print(f"\n{Colors.BLUE}{'='*60}{Colors.END}")
    print(f"{Colors.BLUE}Testando todas as vozes{Colors.END}")
    print(f"{Colors.BLUE}{'='*60}{Colors.END}\n")
    
    results = {}
    
    for voice in voices:
        print(f"\n{Colors.YELLOW}► Testando voz: {voice}{Colors.END}")
        output_file = f"test_{voice}.mp3"
        success = test_tts(text, voice, output_file)
        results[voice] = success
        
        if not success:
            break
    
    # Resumo
    print(f"\n{Colors.BLUE}{'='*60}{Colors.END}")
    print(f"{Colors.BLUE}Resumo dos Testes{Colors.END}")
    print(f"{Colors.BLUE}{'='*60}{Colors.END}\n")
    
    for voice, success in results.items():
        status = f"{Colors.GREEN}✓{Colors.END}" if success else f"{Colors.RED}✗{Colors.END}"
        print(f"  {status} {voice}")
    
    total = len(results)
    passed = sum(results.values())
    
    print(f"\n{Colors.YELLOW}Total: {passed}/{total} vozes testadas{Colors.END}\n")


def main():
    """Função principal."""
    if len(sys.argv) > 1:
        command = sys.argv[1].lower()
        
        if command == "all":
            # Testar todas as vozes
            test_all_voices()
        else:
            # Testar voz específica
            voice = sys.argv[1]
            text = " ".join(sys.argv[2:]) if len(sys.argv) > 2 else "Olá! Este é um teste de conversão de texto para voz."
            test_tts(text, voice)
    else:
        # Teste padrão
        text = "Olá! Este é um teste do sistema de Text-to-Speech do IVIBE Voicebot. Como você está hoje?"
        test_tts(text)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(f"\n\n{Colors.YELLOW}Teste interrompido pelo usuário.{Colors.END}")
        sys.exit(0)
