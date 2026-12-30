@echo off
rem Starts the backend and the frontend in two minimized windows, then opens the browser.
rem To stop the app, close the two minimized windows (imyong-backend and npm run dev).
netstat -ano | findstr /r /c:":8000 .*LISTENING" >nul || start "imyong-backend" /min /d "%~dp0backend" cmd /k uv run uvicorn app.main:app --reload --port 8000
netstat -ano | findstr /r /c:":3000 .*LISTENING" >nul || start "imyong-frontend" /min /d "%~dp0frontend" cmd /k npm run dev
echo Starting... the browser will open when the app is ready.
for /l %%i in (1,1,60) do (
  curl -sf -o nul --max-time 5 http://localhost:8000/api/health && curl -sf -o nul --max-time 20 http://localhost:3000 && goto ready
  ping -n 2 127.0.0.1 >nul
)
echo The app did not start. Open the two minimized windows and check the message.
pause
exit /b 1
:ready
start "" http://localhost:3000
