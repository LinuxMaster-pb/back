"""Seed LinuxMaster 기출문제 from cbtbank.kr into the database.

Scrapes exam pages from cbtbank.kr, parses questions, deduplicates by content,
and inserts them as PUBLISHED questions into the TiDB/SQLite database.

Usage:
    source .venv/bin/activate
    DATABASE_URL=sqlite:///./linuxmaster.db python seed_questions.py
"""

import json
import os
import re
import sys
from typing import Optional

from playwright.sync_api import sync_playwright

# Ensure app is importable
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

os.environ.setdefault("DATABASE_URL", "sqlite:///./linuxmaster.db")

from app.database import SessionLocal, engine  # noqa: E402
from app.models.category import Category  # noqa: E402
from app.models.question import Question  # noqa: E402
from app.models.base import Base  # noqa: E402


# ---------------------------------------------------------------------------
# Category mapping: 과목번호 -> standardized category name
# ---------------------------------------------------------------------------
CATEGORY_MAP = {
    "1과목": "리눅스 운영 및 관리",
    "2과목": "리눅스 활용",
    "3과목": "리눅스 시스템 관리",
    "4과목": "리눅스 네트워크 관리",
    # Also handle possible variants / raw names
    "리눅스 운영 및 관리": "리눅스 운영 및 관리",
    "리눅스 활용": "리눅스 활용",
    "리눅스 시스템 관리": "리눅스 시스템 관리",
    "리눅스 네트워크 관리": "리눅스 네트워크 관리",
}


# Suffixes that sometimes get appended to subject names on cbtbank.kr
_CATEGORY_SUFFIXES = ("리눅스배우기", "자세히 알아보기", "보기", "바로가기")


def _strip_suffix(raw: str) -> str:
    """Remove known junk suffixes from a raw category string."""
    for suf in _CATEGORY_SUFFIXES:
        if raw.endswith(suf):
            raw = raw[: -len(suf)].strip()
    return raw


def _normalize_category_name(raw: str | None) -> str:
    """Map a raw subject string to a canonical category name."""
    if not raw:
        return "리눅스 개요"
    raw = _strip_suffix(raw.strip())
    # Direct match
    if raw in CATEGORY_MAP:
        return CATEGORY_MAP[raw]
    # Contains match (both directions)
    for key, val in CATEGORY_MAP.items():
        if key in raw or raw in key:
            return val
    return raw

# Difficulty mapping from 정답률 (lower correct rate = harder)
def _difficulty_from_rate(rate: Optional[int]) -> str:
    if rate is None:
        return "NORMAL"
    if rate < 40:
        return "HARD"
    if rate < 60:
        return "NORMAL"
    return "EASY"


def _parse_questions(text: str) -> list[dict]:
    """Parse the raw page text into a list of question dicts.

    Expected text structure per question:

        N. 문제내용
        보기1
        보기2
        보기3
        보기4
        (정답률: XX%)
        정답공유체크작성해설 X

    Also handles 과목 headers like "2과목: 리눅스 활용".
    """
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    questions: list[dict] = []
    current_category = None

    i = 0
    while i < len(lines):
        line = lines[i]

        # Detect subject header: "N과목" optionally followed by name on next line
        m_subj = re.match(r"^(\d)과목(?::\s*(.+))?$", line)
        if m_subj:
            subj_key = m_subj.group(1) + "과목"  # e.g. "1과목"
            subj_name = m_subj.group(2)
            if not subj_name and i + 1 < len(lines):
                # Subject name may be on the next line
                subj_name = lines[i + 1]
                i += 1  # consume the name line
            current_category = _normalize_category_name(
                CATEGORY_MAP.get(subj_key, subj_name) if subj_name else None
            )
            i += 1
            continue

        # Detect question start: "N. ..."
        m_q = re.match(r"^(\d+)\.\s*(.+)$", line)
        if m_q:
            qnum = int(m_q.group(1))
            content = m_q.group(2).strip()

            # Collect the next 4 lines as choices
            choices: list[str] = []
            j = i + 1
            while j < len(lines) and len(choices) < 4:
                cand = lines[j]
                # Stop if we hit another question or subject header
                if re.match(r"^\d+\.\s", cand) or re.match(r"^\d과목", cand):
                    break
                choices.append(cand)
                j += 1

            if len(choices) < 4:
                i += 1
                continue

            # Look for 정답률 / 정답 line
            answer_rate: Optional[int] = None
            answer_key: Optional[str] = None
            k = j
            while k < len(lines) and k < j + 3:
                ln = lines[k]
                m_rate = re.search(r"정답률:\s*(\d+)%", ln)
                if m_rate:
                    answer_rate = int(m_rate.group(1))
                m_ans = re.search(r"정답공유체크작성해설\s*([1-4])", ln)
                if m_ans:
                    ans_idx = int(m_ans.group(1)) - 1  # 0-based
                    answer_key = chr(ord("A") + ans_idx)
                k += 1

            questions.append(
                {
                    "question_number": qnum,
                    "content": content,
                    "choices": choices,
                    "answer": answer_key,
                    "answer_rate": answer_rate,
                    "category": current_category,
                }
            )
            i = k
            continue

        i += 1

    return questions


def _slug_for_dedup(content: str) -> str:
    """Normalize question content for dedup comparison."""
    return re.sub(r"\s+", " ", content.strip()).lower()


def seed_exam(page_url: str, db, category_cache: dict, seen_contents: set) -> dict:
    """Scrape one exam page and insert new questions. Returns stats."""
    stats = {"scraped": 0, "inserted": 0, "duplicates": 0, "errors": 0}

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.set_default_timeout(30000)
        try:
            page.goto(page_url, wait_until="networkidle")
            page.wait_for_timeout(4000)
            text = page.locator("body").inner_text()
        except Exception as exc:  # noqa: BLE001
            print(f"  [ERROR] Failed to load {page_url}: {exc}")
            browser.close()
            stats["errors"] += 1
            return stats
        browser.close()

    parsed = _parse_questions(text)
    stats["scraped"] = len(parsed)

    for q in parsed:
        raw_cat = q["category"] or "리눅스 개요"
        cat_name = _normalize_category_name(raw_cat)
        if cat_name not in category_cache:
            cat = db.query(Category).filter(Category.name == cat_name).first()
            if cat is None:
                cat = Category(name=cat_name, description=f"{cat_name} 카테고리")
                db.add(cat)
                db.flush()
            category_cache[cat_name] = cat.id

        content_slug = _slug_for_dedup(q["content"])
        if content_slug in seen_contents:
            stats["duplicates"] += 1
            continue
        seen_contents.add(content_slug)

        choices_json = json.dumps(
            [{"key": chr(ord("A") + idx), "text": c} for idx, c in enumerate(q["choices"])],
            ensure_ascii=False,
        )

        question = Question(
            category_id=category_cache[cat_name],
            content=q["content"],
            choices=choices_json,
            answer=q["answer"] or "A",
            explanation=None,
            difficulty=_difficulty_from_rate(q["answer_rate"]),
            status="PUBLISHED",
        )
        db.add(question)
        stats["inserted"] += 1

    db.commit()
    return stats


def main():
    # 2급 필기 exams (2008-2023): pattern r220YYMMDD
    exam_urls = []
    for yy_mm_dd in [
        "230610", "230311", "220903", "220611", "211211", "210911", "210313",
        "201212", "201010", "200613", "191214", "190921", "190615", "190316",
        "181208", "180908", "180609", "180310", "171202", "170909", "170610",
        "170311", "161203", "160910", "160611", "160312", "151205", "150912",
        "150613", "150314", "141206", "140913", "140614", "140308", "131207",
        "130916", "130617", "130312", "121210", "120910", "120611", "120313",
        "111210", "110903", "110611", "110312", "101204", "100904", "100612",
        "100313", "091207", "090906", "090607", "090315", "081116", "080831",
        "080601", "080316", "080120",
    ]:
        exam_urls.append(f"https://cbtbank.kr/exam/r220{yy_mm_dd}")

    # 1급 필기 exams (2002-2015): pattern r120YYMMDD
    for yy_mm_dd in [
        "150314", "140913", "140308", "130914", "130309", "120908", "120310",
        "110903", "110312", "100904", "100313", "090906", "090315", "080831",
        "080601", "080316", "080120", "070819", "070527", "070318", "060903",
        "050903", "050319", "041031", "040523", "031004", "030607", "030111",
        "020831", "020519",
    ]:
        exam_urls.append(f"https://cbtbank.kr/exam/r120{yy_mm_dd}")

    db = SessionLocal()
    category_cache: dict = {}
    seen_contents: set = set()

    # Load existing question contents for dedup
    existing = db.query(Question.content).all()
    for (content,) in existing:
        seen_contents.add(_slug_for_dedup(content))

    print(f"Existing questions in DB: {len(seen_contents)}")
    print(f"Exams to scrape: {len(exam_urls)}")
    print()

    total_inserted = 0
    total_duplicates = 0

    for url in exam_urls:
        print(f"Scraping {url} ...")
        result = seed_exam(url, db, category_cache, seen_contents)
        total_inserted += result["inserted"]
        total_duplicates += result["duplicates"]
        print(
            f"  scraped={result['scraped']} inserted={result['inserted']} "
            f"duplicates={result['duplicates']} errors={result['errors']}"
        )

    # Print category summary
    print("\n--- Category Summary ---")
    for name, cat_id in category_cache.items():
        count = db.query(Question).filter(Question.category_id == cat_id).count()
        print(f"  {name} (id={cat_id}): {count} questions")

    total = db.query(Question).count()
    print(f"\nTotal questions in DB: {total}")
    print(f"Newly inserted: {total_inserted}, Duplicates skipped: {total_duplicates}")

    db.close()


if __name__ == "__main__":
    main()
