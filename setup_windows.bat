@echo off
echo Creazione dell'ambiente virtuale...
py -m venv venv
call venv\Scripts\activate
echo Installazione dei pacchetti...
py -m pip install -r requirements.txt
echo Preparazione del database...
py manage.py migrate
echo.
echo Il progetto è pronto.
echo Crea l'amministratore con: py manage.py createsuperuser
echo Poi avvia il server con: py manage.py runserver 8000
pause
