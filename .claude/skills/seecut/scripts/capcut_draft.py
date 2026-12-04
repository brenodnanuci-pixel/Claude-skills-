#!/usr/bin/env python3
"""把 jianying_plan.py 生成的 plan.json 直接写成 CapCut（国际版）/ 剪映 5.9 及以下 的草稿，免 jianying-headless 引擎。
用 pyJianYingDraft（Apache-2.0，可商用）：pip install pyJianYingDraft
用法: python capcut_draft.py jianying/plan.json [--drafts <草稿根目录>] [--name 草稿名] [--replace]
  --drafts 默认 Windows CapCut：%LOCALAPPDATA%\\CapCut\\User Data\\Projects\\com.lveditor.draft
  写之前先关掉 CapCut；写完重开，首页就有这个草稿。
坐标/缩放约定与 plan 相同（scale=1=适应画布，x/y 以半画布为 1、y 向上为正），pyJianYingDraft 用的也是这套。
限制：信息层是透明 PNG + 不透明度淡入淡出（弹簧/手绘动画只在渲染成片里有）；剪映 6+ 中文版草稿加密，本脚本不支持。
"""
import argparse, json, os, sys

import pyJianYingDraft as draft
from pyJianYingDraft import (AudioSegment, ClipSettings, KeyframeProperty, TrackSpec, TrackType, VideoSegment, trange)

KF = {'x': KeyframeProperty.position_x, 'y': KeyframeProperty.position_y,
      'scale': KeyframeProperty.uniform_scale, 'opacity': KeyframeProperty.alpha}


def default_drafts():
    return os.path.join(os.environ.get('LOCALAPPDATA', os.path.expanduser('~')), 'CapCut', 'User Data', 'Projects', 'com.lveditor.draft')


def build(plan, drafts, name, replace):
    cv = plan['canvas']
    path = os.path.abspath  # manifest 是绝对路径；sfx 的 sons/ 相对路径按当前目录（工程根）解析
    script = draft.DraftFolder(drafts).create_draft(name, cv['width'], cv['height'], int(round(cv['fps'])), allow_replace=replace)
    nv = na = 0
    for t in plan['tracks']:
        video = t['type'] == 'video'
        if video: nv += 1
        else: na += 1
        tname = f"{'video' if video else 'audio'}_{nv if video else na}"
        ref = script.append_track(TrackSpec(TrackType.video if video else TrackType.audio, tname))
        for s in t['segments']:
            tr = trange(s['start_us'], s['duration_us'])
            src = trange(s['source_start_us'], s.get('source_duration_us', s['duration_us'])) if 'source_start_us' in s else None
            if video:
                sc = s.get('scale', 1.0)
                seg = VideoSegment(path(s['source']), tr, source_timerange=src, volume=s.get('volume', 1.0),
                                   clip_settings=ClipSettings(scale_x=sc, scale_y=sc, transform_x=s.get('x', 0.0), transform_y=s.get('y', 0.0)))
                for k, pts in (s.get('keyframes') or {}).items():
                    for p in pts: seg.add_keyframe(KF[k], p['at_us'], p['value'])
            else:
                seg = AudioSegment(path(s['source']), tr, source_timerange=src, volume=s.get('volume', 1.0))
            script.add_segment(seg, ref)
    script.save()
    return os.path.join(drafts, name), nv, na


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('plan'); ap.add_argument('--drafts', default=default_drafts()); ap.add_argument('--name'); ap.add_argument('--replace', action='store_true')
    a = ap.parse_args()
    plan = json.load(open(a.plan, encoding='utf-8'))
    if not os.path.isdir(a.drafts):
        sys.exit(f'草稿根目录不存在：{a.drafts}\n先打开一次 CapCut 新建个空草稿让它建目录，或用 --drafts 指到 CapCut 设置里显示的草稿位置')
    out, nv, na = build(plan, a.drafts, a.name or plan['name'], a.replace)
    print(f'✓ CapCut 草稿：{out}（视频轨 {nv} / 音频轨 {na}）→ 关掉再打开 CapCut，首页就能看到')
