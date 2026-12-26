#!/usr/bin/env python3
"""더블클릭으로 여는 맥 앱(~/Applications/KOCO 설정 도우미.app)을 만든다.

  python3 tools/make_app.py

앱 안에는 짧은 실행 스크립트만 들어 있다. 실제 프로그램은 이 프로젝트 폴더의 app.py이고,
앱을 누르면 서버를 켠 뒤(이미 켜져 있으면 그대로) 주소창 없는 Chrome 창으로 화면을 연다.
다시 만들어도 같은 자리에 덮어쓴다.
"""
import plistlib
import shutil
import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw

PROJECT = Path(__file__).resolve().parent.parent
APP = Path.home() / "Applications" / "KOCO 설정 도우미.app"

LAUNCHER = f"""#!/bin/zsh
# KOCO 설정 기록 도우미 실행기 — tools/make_app.py가 만든 파일
# 로그인 셸(-l)로 실행해야 ~/.zprofile(파이썬 경로)과 ~/.zshrc(API 키)를 읽는다.
# 폴더 경로는 명령 글자 안에 끼워 넣지 않고 따로 넘긴다($1). 경로에 ' 같은 글자가 있어도 깨지지 않게.
DIR="{PROJECT}"
/bin/zsh -lic 'cd "$1" && nohup python3 app.py --open >> "$1/.app.log" 2>&1 &!' zsh "$DIR" >/dev/null 2>&1
"""

# 화면과 같은 색: 코발트 바탕, 기록 종이, 근거 형광펜(호박색), 잉크
COBALT, PAPER, LINE, MARK, INK = "#2C47C9", "#F7F8F5", "#C9CEC7", "#E3A21A", "#1E2421"


def draw_icon(size=1024):
    """맥 아이콘 격자(824px 둥근 사각형) 안에: 기록 종이 한 장 + 형광펜 줄 + 돋보기."""
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    pad = 100
    d.rounded_rectangle([pad, pad, size - pad, size - pad], radius=185, fill=COBALT)
    # 종이
    px0, py0, px1, py1 = 250, 215, 690, 790
    d.rounded_rectangle([px0, py0, px1, py1], radius=36, fill=PAPER)
    # 줄 (하나는 형광펜)
    y = 300
    for i, w in enumerate([330, 290, 340, 250, 310, 200]):
        color = MARK if i == 2 else LINE
        h = 34 if i == 2 else 22
        d.rounded_rectangle([px0 + 55, y, px0 + 55 + w, y + h], radius=h // 2, fill=color)
        y += 72
    # 돋보기
    cx, cy, r = 650, 640, 120
    d.line([cx + 70, cy + 70, cx + 175, cy + 175], fill=INK, width=58)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=PAPER, outline=INK, width=44)
    d.rounded_rectangle([cx - 70, cy - 36, cx + 50, cy - 8], radius=14, fill=MARK)    # 확대된 형광펜 줄
    d.rounded_rectangle([cx - 70, cy + 18, cx + 20, cy + 40], radius=11, fill=LINE)   # 확대된 보통 줄
    return img


def make_icns(dest):
    base = draw_icon()
    with tempfile.TemporaryDirectory() as tmp:
        iconset = Path(tmp) / "AppIcon.iconset"
        iconset.mkdir()
        for s in (16, 32, 128, 256, 512):
            base.resize((s, s), Image.LANCZOS).save(iconset / f"icon_{s}x{s}.png")
            base.resize((s * 2, s * 2), Image.LANCZOS).save(iconset / f"icon_{s}x{s}@2x.png")
        subprocess.run(["iconutil", "-c", "icns", str(iconset), "-o", str(dest)], check=True)
    base.save(PROJECT / "tools" / "icon.png")


def main():
    if APP.exists():
        shutil.rmtree(APP)
    (APP / "Contents" / "MacOS").mkdir(parents=True)
    (APP / "Contents" / "Resources").mkdir()
    launcher = APP / "Contents" / "MacOS" / "launcher"
    launcher.write_text(LAUNCHER, encoding="utf-8")
    launcher.chmod(0o755)
    make_icns(APP / "Contents" / "Resources" / "AppIcon.icns")
    with open(APP / "Contents" / "Info.plist", "wb") as f:
        plistlib.dump({
            "CFBundleName": "KOCO 설정 도우미",
            "CFBundleDisplayName": "KOCO 설정 도우미",
            "CFBundleIdentifier": "local.erp-rag-mini.koco-helper",
            "CFBundleExecutable": "launcher",
            "CFBundleIconFile": "AppIcon",
            "CFBundlePackageType": "APPL",
            "CFBundleShortVersionString": "1.0",
            "LSUIElement": True,          # 실행기는 바로 끝나므로 Dock에서 튀어 오르지 않게
        }, f)
    subprocess.run(["touch", str(APP)])  # Finder가 새 아이콘을 읽게
    print(f"만들었습니다: {APP}")


if __name__ == "__main__":
    main()
