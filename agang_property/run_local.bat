@echo off
cd /d "%~dp0"
set LOCAL_SQLITE=1
set SUPABASE_STORAGE_ENABLED=false
.venv\Scripts\python.exe manage.py runserver 127.0.0.1:8000
