# Install required packages
Write-Host "Installing required packages..." -ForegroundColor Yellow
pip install -r requirements.txt

# Get local IP address
$IP = (Get-NetIPConfiguration | Where-Object { $_.IPv4DefaultGateway -ne $null -and $_.NetAdapter.Status -ne "Disconnected" }).IPv4Address.IPAddress

Write-Host ""
Write-Host "Starting MediScan AI application..." -ForegroundColor Green
Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  ACCESS FROM YOUR PHONE:" -ForegroundColor White
Write-Host "  http://$IP`:8501" -ForegroundColor Yellow
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Make sure your phone is connected to the same WiFi network!" -ForegroundColor Red
Write-Host "Press Ctrl+C to stop the application" -ForegroundColor White
Write-Host ""

# Start Streamlit
streamlit run medical_app.py --server.address=0.0.0.0 --server.port=8501
