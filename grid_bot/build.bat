@echo off
chcp 65001 >nul
title GridBot 打包工具

echo ================================================
echo  GridBot 一键打包脚本
echo ================================================
echo.

:: 检查 Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未检测到 Python，请先安装 Python 3.10+
    echo 下载地址: https://www.python.org/downloads/
    pause & exit /b 1
)

:: 安装依赖
echo [1/4] 安装 Python 依赖...
pip install pyinstaller MetaTrader5 requests customtkinter -q
if errorlevel 1 (
    echo [错误] 依赖安装失败，请检查网络或 pip 配置
    pause & exit /b 1
)
echo      完成

:: PyInstaller 打包
echo [2/4] PyInstaller 打包（首次较慢，约 1-3 分钟）...
pyinstaller GridBot.spec --clean --noconfirm
if errorlevel 1 (
    echo [错误] PyInstaller 打包失败
    pause & exit /b 1
)
echo      完成 → dist\GridBot.exe

:: 检查 Inno Setup
echo [3/4] 检查 Inno Setup...
set ISCC=""
if exist "C:\Program Files (x86)\Inno Setup 6\ISCC.exe" (
    set ISCC="C:\Program Files (x86)\Inno Setup 6\ISCC.exe"
) else if exist "C:\Program Files\Inno Setup 6\ISCC.exe" (
    set ISCC="C:\Program Files\Inno Setup 6\ISCC.exe"
)

if %ISCC%=="" (
    echo [提示] 未检测到 Inno Setup，跳过安装包生成
    echo        如需生成安装包，请先安装 Inno Setup 6:
    echo        https://jrsoftware.org/isdl.php
    echo.
    echo [完成] 可执行文件已生成: dist\GridBot.exe
    pause & exit /b 0
)

:: 生成安装包
echo [4/4] 生成安装包...
mkdir installer_output 2>nul
%ISCC% installer.iss
if errorlevel 1 (
    echo [错误] 安装包生成失败
    pause & exit /b 1
)

echo.
echo ================================================
echo  打包完成！
echo  安装包: installer_output\GridBot_Setup_v1.0.exe
echo ================================================
pause
