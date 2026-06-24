# WeChat Steps

微信步数自动同步脚本，支持多账号配置、动态步数生成、手动执行和 Windows 定时任务自动执行。

## 文件说明

| 文件 | 说明 |
| --- | --- |
| `wechat_sync.py` | 主程序 |
| `config.json` | 账号和步数配置文件 |
| `requirements.txt` | Python 依赖 |
| `立即执行一次.bat` | 立即运行一次同步脚本 |
| `创建定时任务.bat` | 通过命令行创建 Windows 定时任务 |
| `wechat_sync.log` | 运行日志，自动生成，不建议提交到 Git |

## 环境要求

- Windows 10 / Windows 11
- Python 3.8+
- 可正常访问同步接口的网络环境

## 安装依赖

在项目目录打开命令行，执行：

```bash
pip install -r requirements.txt
```

## 配置账号

编辑 `config.json`：

```json
{
    "accounts": [
        {
            "user": "demo-1",
            "password": "123456",
            "steps": "25812"
        },
        {
            "user": "demo-2",
            "password": "123456",
            "steps": "20000"
        }
    ],
    "dynamic_steps": {
        "enabled": true,
        "min_steps": 18800,
        "max_steps": 28800
    }
}
```

字段说明：

- `user`：账号用户名
- `password`：账号密码
- `steps`：基础步数
- `dynamic_steps.enabled`：是否启用动态步数
- `min_steps` / `max_steps`：动态步数的最小值和最大值

## 手动运行

方式一：双击运行：

```text
立即执行一次.bat
```

方式二：在项目目录执行：

```bash
python wechat_sync.py
```

执行结果会写入 `wechat_sync.log`。

## 使用批处理创建定时任务

项目已提供 `创建定时任务.bat`，默认创建任务：

- 任务名称：`WechatSync`
- 执行时间：每天 `13:30`
- 执行命令：运行当前目录下的 `wechat_sync.py`

操作步骤：

1. 右键点击 `创建定时任务.bat`
2. 选择“以管理员身份运行”
3. 等待提示创建成功
4. 后续每天会自动执行

如需修改执行时间，编辑 `创建定时任务.bat`，找到：

```bat
/st 13:30
```

改成需要的时间，例如：

```bat
/st 09:00
```

## 使用 taskschd.msc 手动配置定时任务

也可以通过 Windows 图形界面创建定时任务。

### 打开任务计划程序

1. 按键盘 `Win + R`
2. 输入：

```text
taskschd.msc
```

3. 按回车，打开“任务计划程序”

### 创建基本任务

1. 点击右侧“创建基本任务...”
2. 名称填写：

```text
WechatSync
```

3. 触发器选择“每天”
4. 设置开始时间，例如：

```text
13:30
```

5. 操作选择“启动程序”

### 配置启动程序

“程序或脚本”填写 Python 路径，例如：

```text
python
```

如果系统无法识别 `python`，请填写 Python 的完整路径，例如：

```text
C:\Users\Administrator\AppData\Local\Programs\Python\Python311\python.exe
```

“添加参数”填写：

```text
wechat_sync.py
```

“起始于”填写项目目录，例如：

```text
C:\Users\Administrator\Desktop\wechat_sync_project
```

### 建议勾选项

创建完成后，右键任务 `WechatSync`，点击“属性”，建议检查：

- “常规”页：勾选“使用最高权限运行”
- “触发器”页：确认每天执行时间正确
- “操作”页：确认程序、参数、起始目录正确
- “条件”页：如不希望受电源限制影响，可取消“只有在计算机使用交流电源时才启动此任务”
- “设置”页：可勾选“如果任务失败，按以下频率重新启动”

## 查看执行结果

执行日志保存在：

```text
wechat_sync.log
```

如果定时任务没有执行，优先检查：

- Python 是否已安装
- `pip install -r requirements.txt` 是否执行成功
- “起始于”目录是否填写为项目目录
- 任务是否勾选“使用最高权限运行”
- `config.json` 是否填写了正确账号和密码

## 注意事项

- 不要把真实账号、密码、日志文件提交到公开仓库。
- 当前仓库示例配置使用 `demo-*` 和 `123456` 作为占位内容。
- 接口主域名已使用 `****` 做占位，实际使用时需要替换为可用接口地址。
