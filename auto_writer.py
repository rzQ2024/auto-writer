#!/usr/bin/env python3
"""
auto_writer.py - الكاتب الآلي (Auto Writer)

وسيط يستقبل أمرك ثم يستدعي الأداة المناسبة لتعبئة الفراغات:
  web      نموذج على موقع  -> autofill  (jayzuccarelli/autofill)
  desktop  برنامج حاسوب    -> Windows-Use (Jeomon/Windows-Use)

القاعدة الثابتة: لا يضغط إرسال أو حفظ أو تأكيد أو دفع. تراجع أنت ثم ترسل بنفسك.

Usage:
  python auto_writer.py "عبّي النموذج في https://example.com/register"
  python auto_writer.py --tool desktop "املأ الحقول الفارغة في النافذة المفتوحة"
  python auto_writer.py --profile profile.md "عبّي الفراغات"
  python auto_writer.py --dry-run "افتح برنامج الجرد"      # يعرض المسار فقط
  python auto_writer.py                                      # وضع تفاعلي
"""

from __future__ import annotations

import argparse
import os
import re
import shutil
import subprocess
import sys

URL_RE = re.compile(r"https?://[^\s\"'<>]+", re.IGNORECASE)

# كلمات تدل على نموذج ويب (تُطابَق ككلمات كاملة بعد التطبيع)
WEB_HINTS = {
    "موقع", "رابط", "استماره", "نموذج", "متصفح", "كروم", "ايدج", "صفحه",
    "website", "webpage", "browser", "chrome", "edge", "form", "url",
}
# كلمات تدل على برنامج على سطح المكتب
DESKTOP_HINTS = {
    "برنامج", "تطبيق", "نافذه", "الشاشه", "اكسل", "ورد", "نوتباد", "ويندوز",
    "desktop", "window", "app", "excel", "word", "notepad", "screen",
}
# عبارات من كلمتين
WEB_PHRASES = ("صفحه ويب",)
DESKTOP_PHRASES = ("سطح المكتب", "نوت باد")

AR_PREFIXES = ("وال", "بال", "لل", "ال", "و", "ب", "ل")

SAFETY = (
    "املأ الحقول الفارغة فقط ولا تغيّر حقلاً مملوءاً. "
    "لا تضغط أبداً على إرسال أو حفظ أو تأكيد أو دفع أو حذف. "
    "اتركها للمستخدم ليراجع ثم يرسل بنفسه. "
    "لا تكتب كلمات مرور ولا أرقام بطاقات. توقف واطلب من المستخدم ذلك. "
    "إن لم تعرف قيمة حقل فاتركه فارغاً ولا تخمّن."
)


def normalize(text: str) -> str:
    """يوحّد الحروف العربية ويحذف التشكيل حتى تتطابق الكلمات."""
    text = re.sub(r"[ً-ْـ]", "", text)          # تشكيل وتطويل
    text = re.sub(r"[أإآ]", "ا", text)
    text = text.replace("ة", "ه").replace("ى", "ي")
    return text.lower()


def _words(text: str) -> set[str]:
    words = set(re.findall(r"[a-z]+|[؀-ۿ]+", text))
    extra = set()
    for w in words:                                            # أزل السوابق: الموقع، بالموقع، للموقع
        for p in AR_PREFIXES:
            if w.startswith(p) and len(w) - len(p) >= 2:
                extra.add(w[len(p):])
    return words | extra


def classify(command: str) -> str:
    """يرجع 'web' أو 'desktop'. وجود رابط يحسم الأمر لصالح الويب."""
    if URL_RE.search(command):
        return "web"
    text = normalize(URL_RE.sub(" ", command))
    words = _words(text)
    web = len(words & WEB_HINTS) + sum(p in text for p in WEB_PHRASES)
    desk = len(words & DESKTOP_HINTS) + sum(p in text for p in DESKTOP_PHRASES)
    return "web" if web > desk else "desktop"


def load_profile(path: str | None) -> str:
    if not path:
        return ""
    with open(path, encoding="utf-8") as f:
        return f.read().strip()


def run_web(url: str | None, provider: str | None) -> int:
    exe = shutil.which("autofill")
    if not exe:
        print("autofill غير مثبت على هذا الجهاز.", file=sys.stderr)
        return 127
    if not url:
        print("autofill يحتاج رابطاً. أضف الرابط إلى الأمر.", file=sys.stderr)
        return 2
    cmd = [exe]
    if provider:
        cmd += ["--provider", provider]
    cmd.append(url)  # قائمة وسائط بلا shell
    print("-> autofill:", url)
    return subprocess.call(cmd)


def run_desktop(command: str, profile: str, model: str, max_steps: int, browser: str) -> int:
    if sys.platform != "win32":
        print("مسار سطح المكتب يعمل على ويندوز فقط (Windows-Use).", file=sys.stderr)
        return 3
    try:
        from windows_use import Agent, Browser
        from windows_use.providers.anthropic import ChatAnthropic
    except ImportError:
        print("ثبّت الأداة أولاً: pip install windows-use", file=sys.stderr)
        return 127
    if not os.environ.get("ANTHROPIC_API_KEY"):
        print("اضبط المتغير ANTHROPIC_API_KEY أولاً.", file=sys.stderr)
        return 4

    instructions = [SAFETY]
    if profile:
        instructions.append("بيانات المستخدم التي يجوز استخدامها للتعبئة:\n" + profile)

    agent = Agent(
        llm=ChatAnthropic(model=model),
        browser=getattr(Browser, browser.upper(), Browser.EDGE),
        use_vision=True,
        max_steps=max_steps,
        instructions=instructions,
    )
    print("-> Windows-Use:", command)
    result = agent.invoke(task=command)
    content = getattr(result, "content", None)
    if content:
        print(content)
    return 0


def dispatch(command: str, args: argparse.Namespace, profile: str) -> int:
    command = command.strip()
    if not command:
        return 0
    tool = args.tool if args.tool != "auto" else classify(command)
    m = URL_RE.search(command)
    url = m.group(0) if m else None
    print(f"[الكاتب الآلي] المسار المختار: {tool}")

    if tool == "web":
        rc = run_web(url, args.provider)
        if rc == 127 and sys.platform == "win32":
            print("[الكاتب الآلي] autofill غير متاح، أجرّب Windows-Use على المتصفح.")
            return run_desktop(command, profile, args.model, args.max_steps, args.browser)
        return rc
    return run_desktop(command, profile, args.model, args.max_steps, args.browser)


def main() -> int:
    p = argparse.ArgumentParser(description="الكاتب الآلي: يختار أداة التعبئة المناسبة حسب الأمر")
    p.add_argument("command", nargs="*", help="الأمر. إن تُرك فارغاً يبدأ الوضع التفاعلي")
    p.add_argument("--tool", choices=["auto", "web", "desktop"], default="auto",
                   help="فرض المسار بدل التصنيف التلقائي")
    p.add_argument("--profile", help="ملف نصي ببياناتك لاستخدامها في التعبئة")
    p.add_argument("--provider", help="مزود النموذج لـ autofill: anthropic | openai | ...")
    p.add_argument("--model", default=os.environ.get("AUTO_WRITER_MODEL", "claude-sonnet-4-5"),
                   help="نموذج Windows-Use (أو متغير AUTO_WRITER_MODEL)")
    p.add_argument("--max-steps", type=int, default=25)
    p.add_argument("--browser", default="edge", choices=["edge", "chrome", "firefox"])
    p.add_argument("--dry-run", action="store_true", help="اعرض المسار المختار فقط دون تنفيذ")
    args = p.parse_args()

    profile = load_profile(args.profile)

    def route(cmd: str) -> str:
        return args.tool if args.tool != "auto" else classify(cmd)

    if args.command:
        cmd = " ".join(args.command)
        if args.dry_run:
            print(route(cmd))
            return 0
        return dispatch(cmd, args, profile)

    print("وضع تفاعلي. اكتب أمرك، و q للخروج.")
    while True:
        try:
            cmd = input("أمر> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return 0
        if cmd.lower() in {"q", "quit", "exit", "خروج"}:
            return 0
        if args.dry_run:
            print(route(cmd))
        else:
            dispatch(cmd, args, profile)


if __name__ == "__main__":
    sys.exit(main())
