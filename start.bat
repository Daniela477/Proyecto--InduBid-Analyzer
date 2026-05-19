@echo off
cd /d %~dp0
echo Iniciando InduBid Analyzer...
python -m uvicorn api.api_main:app --reload --host 0.0.0.0 --port 8000
