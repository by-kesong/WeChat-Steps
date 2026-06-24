import requests
import json
import logging
import time
import sys
import os
import random
from datetime import datetime
from apscheduler.schedulers.blocking import BlockingScheduler

# 配置日志
def setup_logging():
    log_format = '%(asctime)s - %(levelname)s - %(message)s'
    
    # 文件处理器 - UTF-8编码
    file_handler = logging.FileHandler('wechat_sync.log', encoding='utf-8')
    file_handler.setLevel(logging.INFO)
    file_handler.setFormatter(logging.Formatter(log_format))
    
    # 控制台处理器 - GBK编码，避免Windows控制台乱码
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(logging.Formatter(log_format))
    
    # 配置logger
    logger = logging.getLogger(__name__)
    logger.setLevel(logging.INFO)
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)
    
    return logger

logger = setup_logging()

class WechatStepSyncer:
    def __init__(self):
        self.base_url = "https://****/api/wechat/step"
        
    def sync_single_account(self, user, password, steps, is_retry=False):
        """
        同步单个账号的步数（只执行一次）
        返回: (success: bool, has_error: bool, error_msg: str)
        - success: 是否成功
        - has_error: 是否有 steps_error（需要重试）
        - error_msg: 错误信息
        """
        url = f"{self.base_url}?user={user}&password={password}&steps={steps}"
        
        try:
            if is_retry:
                logger.info(f"[重试] {user} -> 步数: {steps}")
            else:
                logger.info(f"同步账号 {user} -> 步数: {steps}")
            
            response = requests.get(url, timeout=10)
            
            if response.status_code == 200:
                try:
                    # 解析响应 JSON
                    response_data = response.json()
                    data = response_data.get('data', {})
                    
                    # 检查是否有 steps_error（失败情况，需要重试）
                    if 'steps_error' in data:
                        error_msg = data['steps_error']
                        logger.warning(f"[错误] {user} - {error_msg}")
                        return (False, True, error_msg)
                    
                    # 检查是否有明确的成功标识
                    steps_result = data.get('steps', '')
                    if 'steps' in data and '刷步成功' in str(steps_result):
                        logger.info(f"[成功] {user} - 响应: {response.text}")
                        return (True, False, None)
                    
                    # 没有 steps_error 也没有明确的成功标识，视为成功（避免误判）
                    logger.info(f"[成功] {user} - 响应: {response.text}")
                    return (True, False, None)
                        
                except json.JSONDecodeError:
                    # 响应不是 JSON 格式，记录原始响应
                    logger.info(f"[成功] {user} - 响应: {response.text}")
                    return (True, False, None)
            else:
                logger.error(f"[失败] {user} - 状态码: {response.status_code}")
                return (False, True, f"HTTP状态码: {response.status_code}")
                
        except Exception as e:
            logger.error(f"[异常] {user} - {e}")
            return (False, True, str(e))

def generate_dynamic_steps(base_steps, config):
    """
    生成动态步数
    可以根据配置文件中的 dynamic_steps 设置来生成随机步数
    或者使用账号原有的 steps 值作为基准进行微调
    """
    dynamic_config = config.get('dynamic_steps', {})
    
    if not dynamic_config.get('enabled', False):
        # 如果未启用动态步数，直接返回原始值
        return base_steps
    
    min_steps = dynamic_config.get('min_steps', 18800)
    max_steps = dynamic_config.get('max_steps', 28800)
    
    # 方法1: 完全随机（在 min_steps 和 max_steps 之间）
    # random_steps = random.randint(min_steps, max_steps)
    
    # 方法2: 基于原始步数进行上下浮动 (±10%)
    base_int = int(base_steps) if isinstance(base_steps, str) else base_steps
    variation = int(base_int * 0.3)  # 30% 的浮动范围
    random_steps = random.randint(base_int - variation, base_int + variation)
    
    # 确保在最小和最大范围内
    random_steps = max(min_steps, min(max_steps, random_steps))
    
    logger.info(f"动态步数生成: 原始={base_steps}, 生成={random_steps}")
    return random_steps

def load_config():
    """加载配置文件"""
    try:
        with open('config.json', 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        logger.error(f"配置文件加载失败: {e}")
        return None

def daily_sync_task():
    """每日同步任务"""
    logger.info("=" * 50)
    logger.info("开始执行微信步数同步任务")
    logger.info("=" * 50)
    
    config = load_config()
    if not config or 'accounts' not in config:
        logger.error("[错误] 配置文件错误")
        return
    
    syncer = WechatStepSyncer()
    max_retries = 10  # 最大重试次数
    
    # 准备所有账号信息（包含动态步数）
    all_accounts = []
    for account in config['accounts']:
        original_steps = account["steps"]
        dynamic_steps = generate_dynamic_steps(original_steps, config)
        all_accounts.append({
            'user': account["user"],
            'password': account["password"],
            'steps': dynamic_steps
        })
    
    # 第一轮：执行所有账号
    logger.info("=" * 50)
    logger.info("第一轮：执行所有账号")
    logger.info("=" * 50)
    
    failed_accounts = []  # 失败的账号队列
    success_count = 0
    
    for i, account_info in enumerate(all_accounts, 1):
        logger.info(f"【--------处理账号 ({i}/{len(all_accounts)})--------】")
        
        success, has_error, error_msg = syncer.sync_single_account(
            user=account_info['user'],
            password=account_info['password'],
            steps=account_info['steps'],
            is_retry=False
        )
        
        if success:
            success_count += 1
        elif has_error:
            # 失败且有错误，加入重试队列
            failed_accounts.append({
                'user': account_info['user'],
                'password': account_info['password'],
                'steps': account_info['steps'],
                'error_msg': error_msg,
                'retry_count': 0
            })
        
        # 账号间延迟2秒
        if i < len(all_accounts):
            time.sleep(2)
    
    # 如果所有账号都成功了，直接返回
    if not failed_accounts:
        logger.info("=" * 50)
        logger.info(f"任务完成: 成功 {success_count}/{len(all_accounts)} 个账号")
        logger.info("=" * 50)
        return
    
    # 循环重试失败的账号
    retry_round = 1
    while failed_accounts and retry_round <= max_retries:
        logger.info("=" * 50)
        logger.info(f"第 {retry_round + 1} 轮：重试失败的账号 ({len(failed_accounts)} 个)")
        logger.info("=" * 50)
        
        # 等待1分钟
        logger.info(f"[等待] 1分钟后开始重试...")
        time.sleep(60)
        
        # 重试失败的账号
        still_failed = []
        for idx, account_info in enumerate(failed_accounts, 1):
            account_info['retry_count'] += 1
            logger.info(f"【--------重试账号 ({idx}/{len(failed_accounts)})--------】")
            
            success, has_error, error_msg = syncer.sync_single_account(
                user=account_info['user'],
                password=account_info['password'],
                steps=account_info['steps'],
                is_retry=True
            )
            
            if success:
                success_count += 1
                logger.info(f"[成功] {account_info['user']} - 已从失败队列移除")
            elif has_error:
                # 仍然失败，继续加入队列
                account_info['error_msg'] = error_msg
                still_failed.append(account_info)
                logger.warning(f"[仍失败] {account_info['user']} - 重试次数: {account_info['retry_count']}")
            
            # 账号间延迟2秒
            time.sleep(2)
        
        failed_accounts = still_failed
        retry_round += 1
        
        # 如果所有账号都成功了，退出循环
        if not failed_accounts:
            break
    
    # 最终结果
    logger.info("=" * 50)
    if failed_accounts:
        logger.info(f"任务完成: 成功 {success_count}/{len(all_accounts)} 个账号")
        logger.warning(f"仍有 {len(failed_accounts)} 个账号失败（达到最大重试次数）")
        for account_info in failed_accounts:
            logger.warning(f"  - {account_info['user']}: {account_info['error_msg']}")
    else:
        logger.info(f"任务完成: 成功 {success_count}/{len(all_accounts)} 个账号")
    logger.info("=" * 50)

def test_sync():
    """测试同步功能"""
    print("执行测试同步...")
    daily_sync_task()

def main():
    """主函数"""
    # 直接执行同步任务
    daily_sync_task()

if __name__ == "__main__":
    main()
