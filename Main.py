#!/usr/bin/python3

import sys
import ctypes
import subprocess
from pathlib import Path
import argparse

def is_admin():
    """检查是否以管理员权限运行"""
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except:
        return False

def run_as_admin():
    """以管理员权限重新启动当前脚本（UAC 提示）"""
    ctypes.windll.shell32.ShellExecuteW(
        None, "runas", sys.executable, " ".join(sys.argv), None, 1
    )
    sys.exit()

def seconds_to_mmmmss(seconds):
    """
    将秒数转换为 mmmm:ss 格式（分钟:秒），分钟部分补零到4位，秒部分补零到2位。
    例如 300 秒 → 5 分钟 → '0005:00'；3665 秒 → 61 分钟 → '0061:05'
    """
    minutes = seconds // 60
    secs = seconds % 60
    return f"{minutes:04d}:{secs:02d}"

def get_delay_from_config(config_path, default=300):
    """从 Config.txt 第三行读取延迟秒数，无效则返回默认值"""
    try:
        if config_path.exists():
            lines = config_path.read_text(encoding='utf-8').splitlines()
            if len(lines) >= 3 and lines[2].strip().isdigit():
                return int(lines[2].strip())
    except Exception as e:
        print(f"读取延迟配置时出错: {e}，使用默认值 {default} 秒")
    return default

def install_task(delay_seconds):
    """创建计划任务：登录后延迟执行 nvidia-smi -lgc 200,1050"""
    task_name = "NvidiaGPUClockSetter"
    delay_str = seconds_to_mmmmss(delay_seconds)

    # 命令字符串：cmd /c 后跟实际命令，由于 nvidia-smi 参数包含空格和逗号，整体用双引号括起
    command = 'cmd /c "nvidia-smi -lgc 200,1050"'

    # 先删除可能存在的旧任务（避免冲突）
    subprocess.run(['schtasks', '/delete', '/tn', task_name, '/f'],
                   capture_output=True, shell=True)

    # 创建新任务：登录时触发，延迟 delay_str，以 SYSTEM 最高权限运行
    result = subprocess.run([
        'schtasks', '/create', '/tn', task_name,
        '/tr', command,
        '/sc', 'onlogon',
        '/delay', delay_str,
        '/ru', 'SYSTEM',
        '/rl', 'highest',
        '/f'
    ], capture_output=True, text=True, shell=True)

    if result.returncode == 0:
        print(f"计划任务创建成功，延迟 {delay_seconds} 秒（{delay_str}）")
    else:
        print("计划任务创建失败，错误信息：")
        print(result.stderr)
        sys.exit(1)

def uninstall_task():
    """删除之前创建的计划任务（仅删除指定任务，不伤及其他）"""
    task_name = "NvidiaGPUClockSetter"
    result = subprocess.run(['schtasks', '/delete', '/tn', task_name, '/f'],
                            capture_output=True, text=True, shell=True)
    if result.returncode == 0:
        print("计划任务已删除")
    else:
        # 任务不存在也视为“成功”，仅提示
        print("删除计划任务失败，可能任务不存在或权限不足")
        print(result.stderr)

def main():
    # 检查管理员权限（操作计划任务必须）
    if not is_admin():
        print("需要管理员权限才能操作计划任务，正在尝试以管理员身份重启...")
        run_as_admin()

    # 确定程序所在目录（兼容开发环境和打包后的 exe）
    if getattr(sys, 'frozen', False):
        exe_dir = Path(sys.executable).parent
    else:
        exe_dir = Path(__file__).parent
    config_path = exe_dir / 'AppData' / 'Config.txt'

    # ---------- 原有配置检查与用户确认（原样保留）----------
    if config_path.exists():
        content = config_path.read_text(encoding='utf-8')
        if 'zStarted_once_and_agreed=1z' in content:
            print("配置项存在")
        else:
            print("配置项不存在")
            print("请确认机型为tx9，显卡为3070，或确认强制运行。确认请输入Y，否则输入N")
            user_input = input("请输入：")
            print("你输入的内容是:", user_input)
            if user_input not in ('Y', 'y'):
                sys.exit()
    # ----------------------------------------------------

    # ---------- 写入第一行标记（原样保留）----------
    target_line = 'zStarted_once_and_agreed=1z'
    lines = []
    if config_path.exists():
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                lines = f.readlines()
        except Exception as e:
            print(f"读取文件时出错: {e}")
            return
    if lines:
        lines[0] = target_line + '\n'
    else:
        lines = [target_line + '\n']
    try:
        with open(config_path, 'w', encoding='utf-8') as f:
            f.writelines(lines)
        print(f"已成功将第一行设置为: {target_line}")
    except Exception as e:
        print(f"写入文件时出错: {e}")
        sys.exit()
    # ------------------------------------------------

    # 解析命令行参数
    parser = argparse.ArgumentParser()
    parser.add_argument("-on", help="开启功能", action="store_true")
    parser.add_argument("-off", help="卸载功能", action="store_true")
    args = parser.parse_args()
    on = args.on
    off = args.off
    print("on =", on)
    print("off =", off)

    # 根据参数执行对应操作
    if off:
        uninstall_task()
    elif on:
        delay = get_delay_from_config(config_path, default=300)
        install_task(delay)
    else:
        print("未指定任何操作，请使用 -on 或 -off")

if __name__ == "__main__":
    main()