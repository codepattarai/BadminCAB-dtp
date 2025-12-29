@echo off
title BadminCAB Setup (Administrator)
echo.
echo ==========================================
echo   BadminCAB Setup (Administrator)
echo ==========================================
echo.

net session >nul 2>&1
if %errorLevel% neq 0 (
    echo ERROR: Please run as Administrator
    echo Right-click this file and select "Run as administrator"
    pause
    exit /b 1
)

echo Setting up trusted certificate and firewall...

powershell -ExecutionPolicy Bypass -Command ^
"$cert = New-SelfSignedCertificate -Type CodeSigningCert -Subject 'CN=SKSami' -CertStoreLocation Cert:\LocalMachine\My; ^
Set-AuthenticodeSignature -FilePath '%~dp0BadminCAB.exe' -Certificate $cert; ^
$pubStore = New-Object System.Security.Cryptography.X509Certificates.X509Store('TrustedPublisher', 'LocalMachine'); ^
$pubStore.Open('ReadWrite'); $pubStore.Add($cert); $pubStore.Close(); ^
$rootStore = New-Object System.Security.Cryptography.X509Certificates.X509Store('Root', 'LocalMachine'); ^
$rootStore.Open('ReadWrite'); $rootStore.Add($cert); $rootStore.Close(); ^
New-NetFirewallRule -DisplayName 'BadminCAB' -Direction Inbound -Program '%~dp0BadminCAB.exe' -Action Allow -Profile Any; ^
Write-Output 'Full setup completed - no security warnings should appear'"

echo.
echo ==========================================
echo        Setup Complete!
echo ==========================================
echo BadminCAB is now fully trusted and configured.
echo No security or firewall warnings should appear.
pause
