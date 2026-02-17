#!/usr/bin/python3

import sys
from pathlib import Path
import argparse

def main():
    if getattr(sys, 'frozen', False):
        # 打包成exe后，sys.executable是exe的路径
        exe_dir = Path(sys.executable).parent
    else:
        # 开发时，使用当前脚本所在目录
        exe_dir = Path(__file__).parent
    config_path = exe_dir / 'AppData' / 'Config.txt'
    if config_path.exists():
        content = config_path.read_text(encoding='utf-8')
        if 'zStarted_once_and_agreed=1z' in content:
            print("配置项存在")
        else:
            print("配置项不存在")
            print("请确认机型为tx9，显卡为3070，或确认强制运行。确认请输入Y，否则输入N")
            str = input("请输入：")
            print ("你输入的内容是: ", str)
            if str=="Y":
                pass
            elif str=="y":
                pass
            else:
                sys.exit()

    target_line = 'zStarted_once_and_agreed=1z'

    lines = []
    if config_path.exists():
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                lines = f.readlines()
        except Exception as e:
            print(f"读取文件时出错: {e}")
            return

    # 修改或添加第一行
    if lines:
        # 文件有内容：替换第一行
        lines[0] = target_line + '\n'
    else:
        # 文件为空或不存在：创建新行列表
        lines = [target_line + '\n']

    # 写入文件（覆盖原内容）
    try:
        with open(config_path, 'w', encoding='utf-8') as f:
            f.writelines(lines)
        print(f"已成功将第一行设置为: {target_line}")
    except Exception as e:
        print(f"写入文件时出错: {e}")
        sys.exit()

    
    parser = argparse.ArgumentParser()
    parser.add_argument("-on", help="开启功能", action="store_true")
    parser.add_argument("-off", help="卸载功能", action="store_true")
    args = parser.parse_args()
    on = args.on
    off = args.off
    print("on =",on)
    print("off =",off)
    #上面两行记得注释掉

    if on == 1:
        pass
    elif off == 1:
        pass

if __name__ == "__main__":
    main()