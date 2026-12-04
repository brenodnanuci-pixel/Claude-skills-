#!/usr/bin/env python3
"""素材理解用：让 agy 读一段视频/图片，自带新项目隔离 + 超时 + 代理（跨平台版 agy_read.sh，Windows 用这个）。
用法: python agy_read.py <素材文件> "<要它回答什么>" [超时秒=540] > 输出.txt
长视频先 ffmpeg 切 ≤25s 段并降 540p；prompt 已自动追加"禁后台 OCR/转录子任务"。"""
import os, shutil, subprocess, sys, tempfile

if len(sys.argv) < 3 or not os.path.isfile(sys.argv[1]):
    sys.exit('用法: agy_read.py <文件> "<问题>" [超时秒]')
F, Q = sys.argv[1], sys.argv[2]
T = int(sys.argv[3]) if len(sys.argv) > 3 else 540
env = dict(os.environ)
if env.get('JIANJI_PROXY'):
    px = env['JIANJI_PROXY']; env.update(https_proxy=px, http_proxy=px, HTTPS_PROXY=px, HTTP_PROXY=px)
AGY = os.environ.get('AGY_BIN') or shutil.which('agy') or os.path.expanduser('~/.local/bin/agy')
D = tempfile.mkdtemp(prefix='jianji_read'); N = os.path.basename(F); shutil.copy(F, D)
prompt = f'看 @{N} 。{Q}\n直接凭观看作答，禁止启动任何后台 OCR/转录/采样子任务，不要读取其它文件。'
try:
    rc = subprocess.run([AGY, '-p', prompt, '--new-project', '--add-dir', '.', '--model', 'gemini-4-hydrogen', '--effort', 'high',
                         '--dangerously-skip-permissions', '--print-timeout', f'{T}s'], cwd=D, env=env, timeout=T + 60).returncode
except subprocess.TimeoutExpired:
    print(f'agy 超过 {T + 60}s 未返回', file=sys.stderr); rc = 124
finally:
    shutil.rmtree(D, ignore_errors=True)
sys.exit(rc)
