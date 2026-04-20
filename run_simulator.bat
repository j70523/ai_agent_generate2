@echo off
chcp 65001 >nul
echo ===============================================
echo   Running AI Agent & Trip-Chain Simulator
echo ===============================================
echo.
echo [Step 1] Generating Agents data...
python main.py --num 3
echo.

echo [Step 2] Generating Daily Trip Chains...
python trip_generator.py
echo.

echo ===============================================
echo   Finished! Check agents_with_trips.json !
echo ===============================================
pause
