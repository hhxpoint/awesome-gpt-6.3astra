#!/usr/bin/env python3
"""Generate README.md and README.zh-CN.md from data/works.json.

Usage:
  python scripts/build.py            # validate + write
  python scripts/build.py --check    # validate only (exit 1 on problems)
"""
import json
import sys
import urllib.parse
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / 'data' / 'works.json'

CATEGORIES = [
    ('worlds', 'Worlds and scenes', '世界与场景',
     'Real-time places you can walk, drive or fly through — cities, oceans, palaces and whole planets.',
     '可以走进去、开进去、飞进去的实时场景：城市、海洋、宫殿与整颗星球。'),
    ('modeling', '3D and modeling', '3D 与建模',
     'Blender reconstructions, mechanical assemblies and procedural objects built to survive a close camera.',
     '经得起近景镜头的 Blender 重建、机械结构与程序化物件。'),
    ('games', 'Games', '游戏',
     'Playable builds rather than demos — shooters, fighters, simulators and one-file arcade toys.',
     '能真正玩起来的作品，而不是演示：射击、格斗、模拟与单文件街机。'),
    ('films', 'Films and animation', '短片与动画',
     'Shots and short films rendered from code, without a video model in the loop.',
     '由代码渲染的镜头与短片，全流程没有视频模型参与。'),
    ('graphics', 'Graphics and motion', '图形与动态',
     'Particles, shaders, typography and simulations — the craft underneath everything else.',
     '粒子、着色器、字体与模拟：支撑起其他一切的手艺。'),
]

CAT_META = {c[0]: c for c in CATEGORIES}

UI = {
    'en': dict(
        lang='English', other='简体中文', other_file='README.zh-CN.md',
        tagline='A curated gallery of graphics, 3D, games and films made with **GPT-6.3 Astra** — '
                'short silent previews, every one linked to its original post or repository.',
        intro='GPT-6.3 Astra shipped on 12 December 2026. Within a day people were rebuilding lost '
              'architecture in Blender, generating playable cities in Three.js and rendering short films '
              'frame by frame in code. This list collects the results that hold up when you look closely: '
              '**56 works, 48 animated previews, 5 categories, 12 open-source projects** — no mockups, '
              'no marketing renders, no reposts without credit.',
        stars='Editor’s picks', stars_note='Six works that define what the model can do right now.',
        contents='Contents', all_works='works', preview_count='animated previews',
        github_count='open-source projects', updated='Last updated',
        github='GitHub projects', github_note='Works with source you can read, run and fork.',
        about='About GPT-6.3 Astra', about_body=[
            'Released **12 December 2026** (early access a day earlier), GPT-6.3 Astra is tuned for long, '
            'tool-heavy sessions: native audio/video understanding, a persistent mode that can run for up '
            'to 24 hours, and unusually strong Blender, Three.js and C++ output.',
            'Almost everything here was made in one or two prompts inside a single session — including the '
            'films, which were rendered from code instead of generated as video.',
        ],
        curation='Curation and previews', curation_body=[
            'Every entry is traceable to an original post or repository; the card links straight to it.',
            'Motion first: animated previews are re-encoded to roughly 480 px / 10 fps / 3 s so the whole '
            'page stays light. Eight works are marked **still** because their source only ships a key image.',
            'Quality over quantity: a build qualifies only if the camera can move through it, the game can '
            'be played, or the render survives a second look. Popularity is a signal, not a criterion.',
            'Takedowns are honoured immediately — see [Media rights](#media-rights).',
        ],        contributing='Contributing', contributing_body=(
            'Found something better? Open a [submission issue](.github/ISSUE_TEMPLATE/submit.yml) or send a '
            'pull request. The whole site is generated from `data/works.json`:\n\n'
            '1. Add the preview to `assets/previews/` (GIF or WebP, ≤ 1 MB, ~480 px wide).\n'
            '2. Add one entry to `data/works.json` with both languages.\n'
            '3. Run `python scripts/build.py` and commit the regenerated READMEs.\n\n'
            'Full rules: [CONTRIBUTING.md](CONTRIBUTING.md).'),
        rights='Media rights', rights_body=(
            'Previews and works belong to their creators. They are reproduced here at reduced size for '
            'identification and commentary, always with a link to the original. If you own a work and want '
            'it removed or re-credited, open a [removal issue](.github/ISSUE_TEMPLATE/remove.yml) — it will '
            'be handled without discussion. See [MEDIA-RIGHTS.md](MEDIA-RIGHTS.md).'),
        license='License', license_body=(
            'List text and data are released under **CC0 1.0**. Preview media keeps its original license; '
            'the CC0 dedication does not apply to it.'),
        credits='Credits', credits_body=(
            'Presentation inspired by [awesome-fable-5.2](https://github.com/fengyiqicoder/awesome-fable-5.2). '
            'Seeded from public launch-window posts and community collections, with every link resolved back '
            'to the original creator. Not affiliated with OpenAI.'),
        auto='Generated from `data/works.json` by `scripts/build.py` — edit the data, not the README.',
        likes='likes', views='views', still='still', live='Live', repo='repo',
        dashboard='Live dashboard', dashboard_note='Open the interactive dashboard — filters, charts and the full preview wall, synced every night at 22:30 UTC+8.',
        chart_alt='Live collection statistics, rebuilt nightly at 22:30 UTC+8',
        nightly='Every night at **22:30 UTC+8** a scheduled job re-checks links, appends a snapshot to '
                '`data/history.json`, redraws the chart and dashboard, and parks new GitHub candidates in '
                '`data/inbox.json` for review — nothing is added without passing the quality bar.',
        proj_col='Project', creator_col='Creator', cat_col='Category', what_col='What it is',
        col='columns',
    ),
    'zh': dict(
        lang='简体中文', other='English', other_file='README.md',
        tagline='精选 **GPT-6.3 Astra** 生成的图形、3D、游戏与短片——每张卡片都是静音短预览，'
                '并直接链回原作者的原帖或仓库。',
        intro='GPT-6.3 Astra 于 2026 年 12 月 12 日发布。一天之内，已经有人用它重建消失的建筑、'
              '在 Three.js 里生成可玩的整座城市、逐帧用代码渲染短片。这个列表只收经得起细看的作品：'
              '**56 件作品、48 个动态预览、5 个分类、12 个开源项目**——没有效果图，没有营销渲染，'
              '也没有不署名的搬运。',
        stars='编辑精选', stars_note='六件最能代表当前模型上限的作品。',
        contents='目录', all_works='件作品', preview_count='个动态预览',
        github_count='个开源项目', updated='最后更新',
        github='GitHub 项目', github_note='源码可读、可跑、可 fork 的作品。',
        about='关于 GPT-6.3 Astra', about_body=[
            '**2026 年 12 月 12 日**正式发布（前一天开放早期访问）。GPT-6.3 Astra 面向长时间、'
            '重度使用工具链的会话：原生音视频理解、最长可持续 24 小时的持续模式，'
            '以及明显更强的 Blender、Three.js 与 C++ 生成能力。',
            '这里的作品几乎都是在一两次提示词、一个会话内完成——包括那些短片：'
            '它们是代码逐帧渲染出来的，而不是视频模型生成的。',
        ],
        curation='收录与预览标准', curation_body=[
            '每件作品都能追溯到原帖或仓库，卡片直接链回出处。',
            '动态优先：动图统一压到约 480px / 10fps / 3s，整页加载保持轻量；'
            '有 8 件作品标注 **still（静帧）**，因为原作者只提供了关键图。',
            '宁缺毋滥：要么镜头能在场景里运动，要么游戏真的能玩，要么渲染经得起看第二眼。'
            '热度只是参考，不是标准。',
            '收到下架请求会立即处理，见[媒体权利](#媒体权利)。',
        ],
        contributing='参与贡献', contributing_body=(
            '看到更好的作品？提交 [Issue](.github/ISSUE_TEMPLATE/submit.yml) 或直接发 PR。'
            '整个页面由 `data/works.json` 生成：\n\n'
            '1. 把预览放进 `assets/previews/`（GIF 或 WebP，≤ 1MB，宽约 480px）。\n'
            '2. 在 `data/works.json` 增加一条中英双语条目。\n'
            '3. 运行 `python scripts/build.py`，提交重新生成的 README。\n\n'
            '完整规则见 [CONTRIBUTING.md](CONTRIBUTING.md)。'),
        rights='媒体权利', rights_body=(
            '预览与作品版权归原作者所有。本站以缩小尺寸引用，用于识别与评论，并始终附上原文链接。'
            '如果你是作者并希望下架或修改署名，请提交[下架 Issue](.github/ISSUE_TEMPLATE/remove.yml)，'
            '会直接处理，无需讨论。详见 [MEDIA-RIGHTS.md](MEDIA-RIGHTS.md)。'),
        license='许可', license_body=(
            '列表文字与数据以 **CC0 1.0** 释出；预览媒体保留原作者的许可，CC0 不适用于预览媒体。'),
        credits='致谢', credits_body=(
            '展示方式参考 [awesome-fable-5.2](https://github.com/fengyiqicoder/awesome-fable-5.2)。'
            '条目源自公开发布期的帖子与社区合集，所有链接都回溯到原作者。与 OpenAI 无隶属关系。'),
        auto='本页由 `scripts/build.py` 从 `data/works.json` 生成——请改数据，不要手改 README。',
        likes='赞', views='阅读', still='静帧', live='在线体验', repo='仓库',
        dashboard='实时看板', dashboard_note='打开交互式看板——筛选、图表与完整预览墙，每晚 22:30（UTC+8）自动同步。',
        chart_alt='合集实时统计图，每晚 22:30（UTC+8）重建',
        nightly='每晚 **22:30（UTC+8）** 自动任务会复查链接、向 `data/history.json` 追加快照、重绘图表与看板，'
                '并把新发现的 GitHub 候选放进 `data/inbox.json` 待审——不达标不会自动收录。',
        proj_col='项目', creator_col='作者', cat_col='分类', what_col='简介',
        col='列',
    ),
}


def fmt(n):
    if n >= 1_000_000:
        return f'{n / 1_000_000:.1f}M'.replace('.0M', 'M')
    if n >= 1_000:
        return f'{n / 1_000:.1f}K'.replace('.0K', 'K')
    return str(n)


def card(w, L, featured=False):
    t = w['title'][L]
    note = w['note'][L]
    creator = w['creator']
    bits = [f'<a href="{escape(creator["url"])}">{escape(creator["name"])}</a>']
    stats = w.get('stats') or {}
    if stats.get('likes'):
        bits.append(f'{fmt(stats["likes"])} {UI[L]["likes"]}')
    if stats.get('views'):
        bits.append(f'{fmt(stats["views"])} {UI[L]["views"]}')
    if w['preview_kind'] == 'still':
        bits.append(UI[L]['still'])
    if w.get('live'):
        bits.append(f'<a href="{escape(w["live"])}">{UI[L]["live"]}</a>')
    if w.get('source'):
        bits.append(f'<a href="{escape(w["source"])}">GitHub</a>')
    sub = ' · '.join(bits)
    img = (f'<a href="{escape(w["url"])}"><img src="{w["preview"]}" width="320" '
           f'alt="{escape(t)}"></a>')
    if featured:
        return (f'<td width="33%" align="center" valign="top">{img}<br>\n'
                f'<b><a href="{escape(w["url"])}">{escape(t)}</a></b><br>\n'
                f'<sub>{escape(note)}</sub><br>\n<sub>{sub}</sub></td>')
    return (f'<td width="33%" align="center" valign="top">{img}<br>\n'
            f'<b><a href="{escape(w["url"])}">{escape(t)}</a></b><br>\n<sub>{sub}</sub></td>')


def table(works, L, featured=False):
    out = ['<table>']
    for i in range(0, len(works), 3):
        out.append('<tr>')
        row = works[i:i + 3]
        for w in row:
            out.append(card(w, L, featured))
        for _ in range(3 - len(row)):
            out.append('<td width="33%"></td>')
        out.append('</tr>')
    out.append('</table>')
    return '\n'.join(out)


def render(L):
    u = UI[L]
    data = json.loads(DATA.read_text(encoding='utf-8'))
    works = data['works']
    meta = data['meta']
    by_cat = {c[0]: [w for w in works if w['category'] == c[0]] for c in CATEGORIES}
    featured = [w for w in works if w['featured']]
    gh = [w for w in works if w.get('source')]
    n_gif = sum(1 for w in works if w['preview_kind'] == 'gif')

    badges = ' '.join([
        f'![works](https://img.shields.io/badge/works-{len(works)}-7c3aed?style=flat-square)',
        f'![previews](https://img.shields.io/badge/previews-{n_gif}-22d3ee?style=flat-square)',
        f'![categories](https://img.shields.io/badge/categories-{len(CATEGORIES)}-6366f1?style=flat-square)',
        f'![projects](https://img.shields.io/badge/GitHub-{len(gh)}-181717?style=flat-square&logo=github)',
        '![license](https://img.shields.io/badge/license-CC0--1.0-34d399?style=flat-square)',
        f'![updated](https://img.shields.io/badge/updated-{meta["updated"].replace("-", "--")}-94a3b8?style=flat-square)',
    ])
    L2 = []
    a = L2.append
    a(f'<img src="assets/banner.svg" alt="Awesome GPT-6.3 Astra" width="100%">')
    a('')
    a(f'# Awesome GPT-6.3 Astra')
    a('')
    a(f'{u["tagline"]}')
    a('')
    a(badges)
    a('')
    a(f'[English](README.md) · **简体中文**' if L == 'zh' else f'**English** · [简体中文](README.zh-CN.md)')
    a('')
    a(f'<a href="https://hhxpoint.github.io/awesome-gpt-6.3astra/"><img src="assets/stats.svg" '
      f'alt="{escape(u["chart_alt"])}" width="100%"></a>')
    a('')
    a(f'**[{u["dashboard"]} →](https://hhxpoint.github.io/awesome-gpt-6.3astra/)** — {u["dashboard_note"]}')
    a('')
    a('---')
    a('')
    a(u['intro'])
    a('')
    a(f'## {u["stars"]}')
    a('')
    a(u['stars_note'])
    a('')
    a(table(featured, L, featured=True))
    a('')
    a(f'## {u["contents"]}')
    a('')
    anchors = {'worlds': ('worlds-and-scenes', '世界与场景'),
               'modeling': ('3d-and-modeling', '3d-与建模'),
               'games': ('games', '游戏'),
               'films': ('films-and-animation', '短片与动画'),
               'graphics': ('graphics-and-motion', '图形与动态')}
    a(f'- [{u["stars"]}](#{ "editors-picks" if L == "en" else "编辑精选" })')
    a(f'- [{u["dashboard"]}](https://hhxpoint.github.io/awesome-gpt-6.3astra/)')
    for cid, en, zh, _, _ in CATEGORIES:
        anchor = anchors[cid][0] if L == 'en' else anchors[cid][1]
        name = en if L == 'en' else zh
        a(f'- [{name}](#{anchor}) — {len(by_cat[cid])} {u["all_works"]}')
    a(f'- [{u["github"]}](#{ "github-projects" if L == "en" else "github-项目" }) — {len(gh)} {u["github_count"]}')
    a(f'- [{u["about"]}](#{ "about-gpt-63-astra" if L == "en" else "关于-gpt-63-astra" })')
    a(f'- [{u["curation"]}](#{ "curation-and-previews" if L == "en" else "收录与预览标准" })')
    a(f'- [{u["contributing"]}](#{ "contributing" if L == "en" else "参与贡献" }) · '
      f'[{u["rights"]}](#{ "media-rights" if L == "en" else "媒体权利" }) · '
      f'[{u["license"]}](#{ "license" if L == "en" else "许可" })')
    a('')
    for cid, en, zh, blurb_en, blurb_zh in CATEGORIES:
        name = en if L == 'en' else zh
        blurb = blurb_en if L == 'en' else blurb_zh
        a(f'## {name}')
        a('')
        a(f'_{blurb}_ · **{len(by_cat[cid])} {u["all_works"]}**')
        a('')
        a(table(by_cat[cid], L))
        a('')
    a(f'## {u["github"]}')
    a('')
    a(u['github_note'])
    a('')
    a(f'| {u["proj_col"]} | {u["creator_col"]} | {u["cat_col"]} | {u["what_col"]} |')
    a('|---|---|---|---|')
    for w in gh:
        cat = CAT_META[w['category']][1 if L == 'en' else 2]
        what = w['note'][L].replace('|', '\\|')
        parts = urllib.parse.urlparse(w['source']).path.strip('/').split('/')
        repo_name = '/'.join(parts[:2]) if len(parts) >= 2 else w['id']
        a(f'| [{escape(repo_name)}]({escape(w["source"])}) | '
          f'[{escape(w["creator"]["name"])}]({escape(w["creator"]["url"])}) | {cat} | {what} |')
    a('')
    a(f'## {u["about"]}')
    a('')
    for para in u['about_body']:
        a(para)
        a('')
    a(f'## {u["curation"]}')
    a('')
    for item in u['curation_body']:
        a(f'- {item}')
    a(f'- {u["nightly"]}')
    a('')
    a(f'## {u["contributing"]}')
    a('')
    a(u['contributing_body'])
    a('')
    a(f'## {u["rights"]}')
    a('')
    a(u['rights_body'])
    a('')
    a(f'## {u["license"]}')
    a('')
    a(u['license_body'])
    a('')
    a(f'## {u["credits"]}')
    a('')
    a(u['credits_body'])
    a('')
    a('---')
    a('')
    a(f'<sub>{u["auto"]} · {u["updated"]} {meta["updated"]} · '
      f'{len(works)} {u["all_works"]} · {n_gif} {u["preview_count"]} · nightly 22:30 UTC+8</sub>')
    a('')
    return '\n'.join(L2)


def validate():
    data = json.loads(DATA.read_text(encoding='utf-8'))
    works = data['works']
    problems = []
    ids = set()
    for w in works:
        wid = w.get('id')
        if not wid:
            problems.append(f'missing id: {w.get("title")}')
            continue
        if wid in ids:
            problems.append(f'duplicate id: {wid}')
        ids.add(wid)
        for key in ('title', 'note', 'creator', 'url', 'preview', 'preview_kind', 'category'):
            if not w.get(key):
                problems.append(f'{wid}: missing {key}')
        if w['category'] not in CAT_META:
            problems.append(f'{wid}: unknown category {w["category"]}')
        for lng in ('en', 'zh'):
            if not w.get('title', {}).get(lng):
                problems.append(f'{wid}: missing title.{lng}')
            if not w.get('note', {}).get(lng):
                problems.append(f'{wid}: missing note.{lng}')
        p = ROOT / w['preview']
        if not p.exists():
            problems.append(f'{wid}: preview missing on disk: {w["preview"]}')
        elif p.stat().st_size > 2_500_000:
            problems.append(f'{wid}: preview larger than 2.5 MB ({p.stat().st_size} bytes)')
        if w['preview_kind'] not in ('gif', 'still'):
            problems.append(f'{wid}: bad preview_kind')
        if not str(w.get('url', '')).startswith('https://'):
            problems.append(f'{wid}: url must be https')
    if len(works) != len(ids):
        problems.append('duplicate ids reduce work count')
    return problems


def main():
    check = '--check' in sys.argv
    problems = validate()
    data = json.loads(DATA.read_text(encoding='utf-8'))
    n = len(data['works'])
    if problems:
        print(f'{len(problems)} problem(s):')
        for p in problems:
            print(' -', p)
        sys.exit(1)
    print(f'validated {n} works, '
          f'{sum(1 for w in data["works"] if w["preview_kind"] == "gif")} gifs, '
          f'{sum(1 for w in data["works"] if w.get("source"))} github projects')
    if check:
        return
    for name, L in (('README.md', 'en'), ('README.zh-CN.md', 'zh')):
        (ROOT / name).write_text(render(L), encoding='utf-8', newline='\n')
        print('wrote', name)


if __name__ == '__main__':
    main()
