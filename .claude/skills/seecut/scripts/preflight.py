#!/usr/bin/env python3
"""开工预检（跨平台版 preflight.sh，Windows 用这个）：缺什么先报，别跑到一半才发现。
用法: python preflight.py [build目录]"""
import glob, os, re, shutil, subprocess, sys, tempfile

MISS = False
def ok(s): print('  ✓', s)
def bad(s):
    global MISS; MISS = True; print('  ✗', s)
def warn(s): print('  ⚠', s)
def run(cmd, timeout=60, **kw):
    try: p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, **kw); return p.returncode, p.stdout + p.stderr
    except Exception as e: return 1, str(e)

WIN = os.name == 'nt'
env = dict(os.environ)
px = env.get('JIANJI_PROXY')
if px: env.update(https_proxy=px, http_proxy=px, HTTPS_PROXY=env.get('HTTPS_PROXY', px), HTTP_PROXY=env.get('HTTP_PROXY', px))
print('=== SeeCut 预检 ===')
ok('ffmpeg') if shutil.which('ffmpeg') else bad('ffmpeg（Windows: winget install -e --id Gyan.FFmpeg；mac: brew install ffmpeg）')
node = shutil.which('node')
if node:
    v = run([node, '-v'])[1].strip(); major = int(re.sub(r'\D.*', '', v.lstrip('v')) or 0)
    ok(f'node {v}') if major >= 22 else bad(f'node {v} 太旧（HyperFrames 要求 ≥ 22）')
else: bad('node（≥ 22）')
try:
    import faster_whisper  # noqa: F401
    ok('faster_whisper')
except ImportError: bad(f'faster_whisper（{sys.executable} -m pip install faster-whisper）')
AGY = os.environ.get('AGY_BIN') or shutil.which('agy') or os.path.expanduser('~/.local/bin/agy')
if os.path.isfile(AGY) or shutil.which(AGY):
    ok(f'agy {run([AGY, "--version"])[1].strip().splitlines()[0] if run([AGY, "--version"])[1].strip() else ""}')
    if not os.environ.get('SKIP_AGY_PING'):  # 真调一次：装了不等于能用（账号地区/登录/代理）
        td = tempfile.mkdtemp()
        _, PING = run([AGY, '-p', '只回复两个字母：OK', '--new-project', '--add-dir', '.', '--model', 'gemini-4-hydrogen', '--effort', 'high',
                       '--dangerously-skip-permissions', '--print-timeout', '120s'], timeout=150, cwd=td, env=env)
        shutil.rmtree(td, ignore_errors=True)
        if re.search(r'location is not supported|not eligible', PING, re.I): bad('agy 能装不能用：Google 账号地区不受支持（改账号底层地区，不是换 IP）')
        elif re.search(r'Authentication required|not logged in|log ?in', PING, re.I): bad('agy 未登录：终端裸跑一次 agy 完成登录')
        elif 'OK' in PING: ok('agy 实调通过（能看视频的眼睛可用）')
        else: bad('agy 实调没有正常返回（查代理/网络）：' + (PING.strip().splitlines() or [''])[-1][:120])
else: bad('agy（Antigravity CLI；Windows: winget install Google.AntigravityCLI）')
ok('已设代理（地址不打印，防泄露账号密码）') if (os.environ.get('https_proxy') or px) else warn('未设代理（国内网络才需要：JIANJI_PROXY=http://127.0.0.1:1087）')
home = os.path.expanduser('~')
roots = [os.path.join(home, 'Library/Caches/ms-playwright'), os.path.join(home, '.cache/ms-playwright'),
         os.path.join(os.environ.get('LOCALAPPDATA', ''), 'ms-playwright')]
HS = [p for r in roots for n in ('chrome-headless-shell', 'headless_shell', 'chrome-headless-shell.exe', 'headless_shell.exe')
      for p in glob.glob(os.path.join(r, 'chromium_headless_shell-*', '*', n))]
ok(f'无头 Chrome（{os.environ.get("JIANJI_CHROME") or "ms-playwright 缓存"}）') if (os.environ.get('JIANJI_CHROME') or HS) else warn('无 ms-playwright headless shell（npx playwright install chromium-headless-shell，或设 JIANJI_CHROME 指向现成 Chrome）')
NPX = shutil.which('npx.cmd' if WIN else 'npx') or 'npx'
if shutil.which('hyperframes'): ok('hyperframes CLI（全局）')
else:
    rc, out = run([NPX, '-y', 'hyperframes@latest', '--version'], env=env)
    ok(f'hyperframes CLI（npx，{out.strip()}）→ 用 npx -y hyperframes@latest catalog/add') if rc == 0 else bad('hyperframes CLI 不可用（npx 也失败：查网络/代理）→ 官方组件库用不了，先修再开工')
try:
    import pyJianYingDraft  # noqa: F401
    ok('pyJianYingDraft → 可直接出 CapCut 分层草稿（scripts/capcut_draft.py）')
except ImportError: warn(f'没有 pyJianYingDraft（可选，出 CapCut 草稿用）：{sys.executable} -m pip install pyJianYingDraft')
JY = os.environ.get('JIANYING_HEADLESS_ROOT', '<未设置>')
ok(f'剪映草稿引擎（{JY}）→ 交剪映分层草稿') if os.path.isfile(os.path.join(JY, 'engine', 'jy14_headless.py')) else warn('没有剪映草稿引擎（可选）→ 只交成片(带音效) + 分层工程包')
SD = os.path.expanduser(os.environ.get('JIANJI_SFX_DIR', '~/Downloads/音效'))
ok(f'音效库 {SD}（{len(os.listdir(SD))} 个）') if os.path.isdir(SD) else warn(f'本机音效库 {SD} 不存在 → 正常：音效按 SKILL.md 第 7 步从 Openverse 下载到工程 sons/')
if len(sys.argv) > 1:
    B = sys.argv[1]
    ok('project.json') if os.path.isfile(os.path.join(B, 'project.json')) else bad(f'{B}/project.json（配置契约见 references/07）')
    rc, _ = run([node or 'node', '-e', f"require.resolve('playwright-core',{{paths:[{os.path.abspath(B)!r}]}})"])
    ok('playwright-core（工程目录）') if rc == 0 else bad(f'playwright-core：cd {B} && npm i playwright-core（别 sudo）')
print('✅ 必需项齐全' if not MISS else '❌ 有必需项缺失，先装再开工（或报告用户）')
sys.exit(1 if MISS else 0)
