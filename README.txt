微信步数自动同步程序
====================

文件说明
--------
config.json          - 账号配置文件
wechat_sync.py       - 主程序
requirements.txt     - Python依赖包
wechat_sync.log      - 执行日志（自动生成）

创建定时任务.bat      - 创建每天14:00自动执行的定时任务（需要管理员权限）
立即执行一次.bat      - 立即测试同步


使用步骤
--------
1. 安装依赖
   pip install -r requirements.txt

2. 配置账号
   编辑 config.json，填写账号密码

3. 测试功能
   双击"立即执行一次.bat"

4. 创建定时任务
   右键"创建定时任务.bat" → 以管理员身份运行


配置说明
--------
config.json 中：
  - enabled: true   → 启用动态步数（基准值±10%随机）
  - enabled: false  → 使用固定步数
  - min_steps/max_steps → 步数范围限制


修改执行时间
-----------
编辑"创建定时任务.bat"，找到这一行：
  schtasks /create ... /st 14:00 /f

修改 /st 14:00 为你想要的时间，如：
  /st 09:00  → 早上9点
  /st 22:00  → 晚上10点


查看日志
--------
所有执行记录保存在 wechat_sync.log 文件中

