@echo off
echo 🌱 Starting Carbon-Aware Cloud Scheduler Dashboard...
echo.

echo 📱 Starting Backend API Server...
cd backend
start "Backend API" cmd /k python simple_app.py

echo ⏳ Waiting for backend to start...
timeout /t 5 /nobreak > nul

echo 🌐 Starting Frontend Dashboard...
cd ..\frontend
start "Frontend Dashboard" cmd /k npm start

echo.
echo ✅ Dashboard is starting!
echo 🔗 Backend API: http://127.0.0.1:5000
echo 🔗 Frontend Dashboard: http://127.0.0.1:3000
echo.
echo Press any key to continue...
pause > nul
