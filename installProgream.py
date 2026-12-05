import os
import sys
import subprocess
import shutil

installollama = "winget install Ollama.Ollama"
installAI = "ollama pull qwen3:8b"

installDocker = "winget install -e --id Docker.DockerDesktop"


if shutil.which("ollama"):
    print("Ollama is installed.")
else:
    print("Ollama is not installed. Installing Ollama...")
    subprocess.run(installollama, check=True)

if shutil.which("docker"):
    print("Docker is installed.")
else:
    print("Docker is not installed. Installing Docker...")
    subprocess.run(installDocker, check=True)
