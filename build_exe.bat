@echo off
chcp 65001 >nul
echo 正在检查/安装 PyInstaller...
pip install pyinstaller -q
echo.
echo 正在打包为 exe（单文件、无控制台窗口）...
pyinstaller --onefile --windowed --name "泰拉瑞亚种子分析" main.py
echo.
if exist "dist\泰拉瑞亚种子分析.exe" (
    echo 打包完成。exe 位置：dist\泰拉瑞亚种子分析.exe
    start "" "dist"
) else (
    echo 打包可能失败，请检查上方报错。
)
pause
