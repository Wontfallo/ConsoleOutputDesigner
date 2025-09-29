# Tailset Sintering Tally Application - Quick Start Script
# Double-click this file or right-click and "Run with PowerShell"

Write-Host "=========================================" -ForegroundColor Green
Write-Host "Tailset Sintering Tally Application" -ForegroundColor Green
Write-Host "=========================================" -ForegroundColor Green
Write-Host ""

Write-Host "	Press Any Key	"
pause

# Check if we're in the right directory
$currentPath = Get-Location
Write-Host "Starting from: $currentPath"

# Check if requirements.txt exists
if (!(Test-Path "requirements.txt")) {
    Write-Host "❌ requirements.txt not found!" -ForegroundColor Red
    Write-Host "Make sure you're running this from the correct folder." -ForegroundColor Red
    Read-Host "Press Enter to exit"
    exit
}

# Check if app.py exists
if (!(Test-Path "app.py")) {
    Write-Host "❌ app.py not found!" -ForegroundColor Red
    Write-Host "Make sure you're running this from the correct folder." -ForegroundColor Red
    Read-Host "Press Enter to exit"
    exit
}

Write-Host "📦 Installing required packages..." -ForegroundColor Yellow
pip install -r requirements.txt

Write-Host "🚀 Starting application..." -ForegroundColor Yellow
Write-Host "The application will open in your web browser." -ForegroundColor Cyan
Write-Host "Use Ctrl+C to stop the application when finished." -ForegroundColor Cyan
Write-Host ""

# Start the Streamlit application
streamlit run app.py