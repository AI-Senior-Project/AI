import subprocess
import sys
import os
import time


#Never Gonna Give You Up
Gonna = "https://www.youtube.com/watch?v=DLzxrzFCyOs&list=RDDLzxrzFCyOs&start_radio=1"

#Location
docker =r"C:\Program Files\Docker\Docker\Docker Desktop.exe"
Ollama = r"C:\Users\User\AppData\Local\Programs\Ollama\ollama app.exe"

# Path to the Chrome executable
chrome_path = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

#Qdrant
websiteqdrant = "http://localhost:6333/dashboard"
rqdrant = "docker start qdrant"
rqdrantWebsite = "docker run -d --name qdrant -p 6333:6333 -v qdrant_data:/qdrant/storage qdrant/qdrant"

#Location file code
ingest=r"C:\Users\User\Desktop\connet" #localtion file code

#Test Aks ai
runserver = "py -m uvicorn main:app --port 8000"
ps_command = (
    f'Start-Process powershell -ArgumentList "-NoExit", "-Command", '
    f'"Set-Location -LiteralPath \'{ingest}\'; {runserver}"'
)
wedsiteAPI = "http://localhost:8000/docs"

#Run Qdrant and open the website in Chrome
def run_qdrent():
    subprocess.Popen([chrome_path, websiteqdrant])
    subprocess.run(rqdrant, shell=True, check=True,timeout=3000)
    subprocess.run(rqdrantWebsite, shell=True, check=True,timeout=4000)

def add_data_Qdrent():
       subprocess.run([sys.executable, "ingest.py"], cwd=ingest, check=True)

#Run the FastAPI server
def run_times():          
             subprocess.Popen([chrome_path, wedsiteAPI])
             subprocess.run(["powershell","-Command", ps_command], check=True)



subprocess.run(["powershell","-Command", ps_command])
subprocess.Popen([Ollama])
subprocess.Popen([docker])

time.sleep(8)

subprocess.Popen([chrome_path, websiteqdrant])
subprocess.Popen([chrome_path, wedsiteAPI])

time.sleep(1)
subprocess.Popen([chrome_path,Gonna])

subprocess.run(rqdrant, shell=True)
subprocess.run(rqdrantWebsite, shell=True)
subprocess.run([sys.executable, "ingest.py"], cwd=ingest)
