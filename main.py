# SkyBOT 自有插件：刷哔哩哔哩（纯标准库，走B站公开接口）
# 用法：B站热门 / B站解析 <BV号或链接>
import json
import re
import urllib.request

from skybot import Star, command

UA = "Mozilla/5.0 (Linux; Android 11) AppleWebKit/537.36 Chrome/120 Mobile Safari/537.36"


def _api(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Referer": "https://www.bilibili.com/"})
    with urllib.request.urlopen(req, timeout=8) as r:
        return json.loads(r.read().decode("utf-8", "ignore"))


class Main(Star):
    @command("B站热门")
    def popular(self, event):
        try:
            data = _api("https://api.bilibili.com/x/web-interface/popular?ps=10&pn=1")
            items = data.get("data", {}).get("list", [])
        except Exception as e:
            return f"B站热门拉取失败：{e}"
        if not items:
            return "B站热门没拉到数据，稍后再试。"
        lines = ["B站热门："]
        for i, v in enumerate(items[:10], 1):
            lines.append(f"{i}. {v.get('title', '')[:40]}（{v.get('owner', {}).get('name', '')}，{v.get('bvid', '')}）")
        return "\n".join(lines)

    @command("B站解析")
    def parse(self, event):
        m = re.search(r"BV[0-9A-Za-z]{10}", event.text)
        if not m:
            return "用法：B站解析 BV号或视频链接"
        bvid = m.group(0)
        try:
            data = _api(f"https://api.bilibili.com/x/web-interface/view?bvid={bvid}")
            v = data.get("data") or {}
        except Exception as e:
            return f"B站解析失败：{e}"
        if not v:
            return f"没查到 {bvid}（可能已删或BV号不对）。"
        stat = v.get("stat", {})
        return (f"标题：{v.get('title', '')}\n"
                f"UP主：{v.get('owner', {}).get('name', '')}\n"
                f"播放：{stat.get('view', 0)} 弹幕：{stat.get('danmaku', 0)} 点赞：{stat.get('like', 0)}\n"
                f"简介：{(v.get('desc') or '')[:100]}\n"
                f"链接：https://www.bilibili.com/video/{bvid}")
