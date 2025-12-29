@echo off
title BadminCAB Setup (Standard)
echo.
echo =======================================
echo   BadminCAB Setup (Standard)
echo =======================================
echo.
echo Setting up security certificate...

powershell -ExecutionPolicy Bypass -Command ^
"$cert = New-SelfSignedCertificate -Type CodeSigningCert -Subject 'CN=SKSami' -CertStoreLocation Cert:\CurrentUser\My; ^
Set-AuthenticodeSignature -FilePath '%~dp0BadminCAB.exe' -Certificate $cert; ^
$store = New-Object System.Security.Cryptography.X509Certificates.X509Store('TrustedPublisher', 'CurrentUser'); ^
$store.Open('ReadWrite'); $store.Add($cert); $store.Close(); ^
Write-Output 'Setup completed successfully'"

echo.
echo Setup complete! BadminCAB.exe is now signed.
echo If you still see security warnings, try the Admin version.
pause
