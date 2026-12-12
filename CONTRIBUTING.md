# Contributing

Thanks for helping keep this list sharp. It is generated from
[`data/works.json`](data/works.json), so every change is a small data edit plus one preview file.

## The quality bar

A work qualifies only if **at least one** of these is true:

- It is a place or object a camera can move through, and it survives a close look.
- It is a game or interactive build that can actually be played or used.
- It is a film or animation rendered from code, not a video-model output passed off as 3D.
- It is a graphics technique or tool that other people can learn from or run.

Popularity is a signal, not a criterion. A viral screenshot with no build behind it does not qualify.

**Not accepted:** marketing renders, AI video clips without a 3D/code pipeline, reposts where the
original creator is unknown, NSFW content, or anything that cannot be traced to a public original.

## Add a work

1. Drop the preview into `assets/previews/`:
   - Animated: GIF or WebP, about **480 px wide, ≤ 4 s, ≤ 1 MB**.
   - Still (only when the source ships no motion): WebP, about **900 px wide, ≤ 300 KB**.
   - `python scripts/encode_preview.py <input.mp4|gif> <slug>` does the GIF encoding if you have ffmpeg.
2. Add one entry to `data/works.json`:

```json
{
  "id": "kebab-case-slug",
  "category": "worlds",
  "featured": false,
  "title": { "en": "English title", "zh": "中文标题" },
  "note": { "en": "One or two sentences on what makes it worth a look.", "zh": "一两句说明看点。" },
  "url": "https://x.com/handle/status/1234567890123456789",
  "post": "https://x.com/handle/status/1234567890123456789",
  "source": "https://github.com/owner/repo",
  "live": "https://owner.github.io/repo/",
  "creator": { "name": "handle", "url": "https://x.com/handle" },
  "tags": ["Three.js", "Procedural"],
  "preview": "assets/previews/kebab-case-slug.gif",
  "preview_kind": "gif",
  "date": "2026-12-12",
  "stats": { "likes": 1200, "views": 50000 }
}
```

- `category` is one of `worlds`, `modeling`, `games`, `films`, `graphics`.
- `url` is where the card links: the original post, or the live demo for flagship builds.
- `source` and `live` are optional; `stats` is optional and only used for display.
- Both `en` and `zh` are required. Keep notes descriptive, not promotional.

3. Regenerate and check:

```bash
python scripts/build.py          # validates data, writes READMEs
python scripts/build.py --check  # validation only
```

4. Commit the data change, the preview and the regenerated READMEs together. CI fails if the
   READMEs do not match `data/works.json`.

## Replace an entry

Better footage for an existing work is always welcome: replace the file in `assets/previews/`,
update `date` and `stats` in the data, rerun the build. Keep the same `id` so links stay stable.

## Removal and credit

Never argue with a creator. Open the
[removal form](.github/ISSUE_TEMPLATE/remove.yml) or edit the entry yourself if you are the author.

---

## 中文要点

- **门槛**：要么场景能被镜头走进去，要么游戏真能玩，要么短片是代码渲染的。只有一张好看的图不算。
- **预览**：动图约 480px 宽、≤ 4 秒、≤ 1MB；仅当原作者没有动态素材时才用静帧（WebP，约 900px）。
- **数据**：只改 `data/works.json`，中英文字段都必填；改完运行 `python scripts/build.py`，把数据和重新生成的 README 一起提交。
- **署名**：必须链回原作者原帖或仓库，不接受无出处搬运。作者要求下架会立即执行。
