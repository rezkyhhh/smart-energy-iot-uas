@echo off
echo Menjalankan sistem Smart Energy (4 jendela)...
start "1 ERP" cmd /k py erp_mock.py
timeout /t 3 >nul
start "2 CLOUD API" cmd /k py cloud_api.py
timeout /t 3 >nul
start "3 EDGE" cmd /k py edge_processor.py
timeout /t 3 >nul
start "4 DASHBOARD" cmd /k py -m streamlit run dashboard.py
