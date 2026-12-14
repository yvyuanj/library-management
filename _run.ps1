# 云图书馆 · 一键启动
# 使用课程虚拟环境（如路径不同，改下面一行即可）
$py = 'D:\pythonProject1\.venv\企业员工管理系统\Scripts\python.exe'

Set-Location -LiteralPath 'E:\sjk\图书管理系统'

# AI Key 从系统环境变量读取；未配置时助手自动使用本地问答引擎
if (-not $env:AI_API_KEY) {
    Write-Output '提示：未检测到 AI_API_KEY，AI 助手将以本地引擎运行（功能正常）。'
} else {
    Write-Output 'AI 助手：已启用大模型'
}

& $py manage.py runserver 127.0.0.1:8001 --noreload
