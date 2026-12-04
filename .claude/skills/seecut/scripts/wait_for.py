#!/usr/bin/env python3
"""标准等待（跨平台版 wait_for.sh）：等某个后台任务的日志里出现完成标记。禁止手写 until/while 循环。
用法: python wait_for.py <日志文件> <完成标记(ASCII)> <超时秒> [失败标记(ASCII，可选)]
退出码: 0=等到完成标记  1=超时  2=参数错误  3=等到失败标记"""
import os, sys, time

a = sys.argv[1:]
if len(a) < 3: print('用法: wait_for.py <日志> <完成标记> <超时秒> [失败标记]'); sys.exit(2)
LOG, DONE, T, FAIL = a[0], a[1], a[2], (a[3] if len(a) > 3 else '')
if not (DONE + FAIL).isascii(): print('❌ 标记只能用 ASCII（中文在日志里可能被显示成 ???，永远匹配不上）'); sys.exit(2)
if not T.isdigit() or int(T) <= 0: print('❌ 超时必须是正整数秒'); sys.exit(2)
T = int(T)
START = os.path.getsize(LOG) if os.path.exists(LOG) else 0  # 只认启动之后新写的内容，防读到上一轮结果
t0 = time.time()
while time.time() - t0 < T:
    if os.path.exists(LOG):
        with open(LOG, 'rb') as f: f.seek(START); new = f.read().decode('utf-8', 'replace')
        s = int(time.time() - t0)
        if FAIL and FAIL in new: print(f'⛔ 等到失败标记「{FAIL}」（{s}s）：{LOG}'); sys.exit(3)
        if DONE in new: print(f'✓ 等到「{DONE}」（{s}s）：{LOG}'); sys.exit(0)
    time.sleep(5)
print(f'⏰ 超时 {T}s 没等到「{DONE}」：{LOG}（去看日志末尾，别再手写循环接着等）'); sys.exit(1)
