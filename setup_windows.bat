@echo off
echo Krijimi i ambientit virtual...
py -m venv venv
call venv\Scripts\activate
echo Instalimi i paketave...
py -m pip install -r requirements.txt
echo Pergatitja e databazes...
py manage.py migrate
echo.
echo Projekti eshte gati.
echo Krijo administratorin me: py manage.py createsuperuser
echo Pastaj nise me: py manage.py runserver 8000
pause
