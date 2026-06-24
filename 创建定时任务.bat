@echo off
chcp 65001 >nul
echo ============================================
echo 创建定时任务 - 每天中午13:30自动执行
echo ============================================
echo.

REM 检查管理员权限
net session >nul 2>&1
if %errorlevel% neq 0 (
    echo [错误] 请以管理员身份运行！
    echo.
    echo 操作方法：
    echo   右键点击此文件 → 选择"以管理员身份运行"
    echo.
    pause
    exit /b 1
)

cd /d "%~dp0"

REM 删除旧任务（如果存在）
schtasks /delete /tn "WechatSync" /f >nul 2>&1

REM 创建新任务
echo 正在创建任务...
schtasks /create /tn "WechatSync" /tr "python \"%~dp0wechat_sync.py\"" /sc daily /st 13:30 /f

if %errorlevel% equ 0 (
    echo.
    echo ============================================
    echo [成功] 定时任务创建成功！
    echo ============================================
    echo.
    echo 任务名称: WechatSync
    echo 执行时间: 每天 13:30
    echo.
    echo 查看日志: wechat_sync.log
    echo.
) else (
    echo.
    echo [失败] 创建失败，错误代码: %errorlevel%
    echo.
)

pause

