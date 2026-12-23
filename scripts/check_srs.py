#!/usr/bin/env python3
"""templates/srs.md 구조로 쓴 SRS의 형식·연결·표현을 검사한다. 외부 패키지 없음.

사용: python check_srs.py <SRS.md>     오류가 있으면 종료 코드 1
"""
import re
import sys
from collections import Counter

# \b는 "BR-01을"처럼 조사가 붙으면 끝을 못 찾으므로 영숫자만 경계로 본다
ID = re.compile(r"(?<![A-Za-z0-9])(?:SN|EE|IF|UC|QA|CON|BR|TBD)-\d+")
SECTIONS = ["## 1.", "## 2.", "## 3.", "### 4.1", "### 4.2", "### 4.3", "### 4.4", "### 4.5", "## 5.", "## 6."]
IF_ATTRS = ["Name", "External entity", "Purpose", "Type", "Data format", "Valid range",
            "Accuracy / tolerance", "Unit of measure", "Timing", "Relationship"]
QA_PARTS = ["Description", "Source of Stimulus", "Stimulus", "Artifact", "Environment", "Response", "Response Measure"]
VAGUE = re.compile(
    r"적절(?:한|히|하게)|합리적|효율적|효과적|유연(?:한|하게)|좋은|빠른|빠르게|신속|개선된|충분(?:한|히)"
    r"|편의적|편리|단순한|쉬운|쉽게|최소|적어도|최대화|최적화|필요한 경우|필요 시|필요시|가능한 한")
DESIGN = re.compile(r"데이터베이스|(?<![A-Za-z])(?:DB|SQL|ping)(?![A-Za-z])|테이블|모듈|컴포넌트|알고리즘|쿼리|캐시|스레드", re.I)
CONTROL = re.compile(r"^(IF|ELSE|ENDIF|DO|WHILE|확장점)\b")
SYSTEM = re.compile(r"^시스템[은이]\s")

errors, warnings = [], []


def err(line, msg):
    errors.append((line, msg))


def warn(line, msg):
    warnings.append((line, msg))


def cells(row):
    parts = re.split(r"(?<!\\)\|", row.strip().strip("|"))
    return [re.sub(r"\*\*", "", c).strip() for c in parts]


def tables(block):
    """block: [(줄번호, 글)] -> [(머리글, [(줄번호, {열: 값})])]"""
    out, run = [], []
    for item in block + [(0, "")]:
        if item[1].lstrip().startswith("|"):
            run.append(item)
            continue
        if len(run) >= 2:
            head = cells(run[0][1])
            rows = []
            for n, text in run[2:]:
                values = cells(text)
                if len(values) != len(head):
                    err(n, f"표의 칸 수({len(values)})가 머리글({len(head)})과 다르다")
                values += [""] * (len(head) - len(values))
                if any(values):
                    rows.append((n, dict(zip(head, values))))
            out.append((head, rows))
        run = []
    return out


def section(lines, prefix):
    """prefix로 시작하는 제목부터 같거나 높은 단계의 다음 제목 전까지"""
    start = next((i for i, (_, t) in enumerate(lines) if t.startswith(prefix)), None)
    if start is None:
        return []
    level = len(prefix) - len(prefix.lstrip("#"))
    for j in range(start + 1, len(lines)):
        m = re.match(r"(#+) ", lines[j][1])
        if m and len(m.group(1)) <= level:
            return lines[start:j]
    return lines[start:]


def children(block, level):
    """block 안에서 해당 단계 제목별로 나눈다 -> [(줄번호, 제목, 내용)]"""
    out = []
    for n, t in block:
        if t.startswith("#" * level + " "):
            out.append((n, t[level + 1:].strip(), []))
        elif out:
            out[-1][2].append((n, t))
    return out


def find(block, *columns):
    for head, rows in tables(block):
        if all(c in head for c in columns):
            return rows
    return []


def after(block, label):
    """**label** 다음부터 다음 굵은 제목이나 # 제목 전까지"""
    out, on = [], False
    for n, t in block:
        if t.startswith("#"):
            on = False
        if re.match(r"\*\*[^*]+\*\*\s*$", t.strip()):
            on = t.strip().strip("*") == label
        elif on:
            out.append((n, t))
    return out


def names(text):
    return [x.strip() for x in text.split(",") if x.strip() and not x.strip().startswith("-")]


def load(path):
    with open(path, encoding="utf-8-sig") as f:
        raw = f.read()
    # 주석과 코드 블록은 줄 수를 유지한 채 비운다
    blank = lambda m: "\n" * m.group(0).count("\n")
    raw = re.sub(r"<!--.*?-->", blank, raw, flags=re.S)
    raw = re.sub(r"^```.*?^```", blank, raw, flags=re.S | re.M)
    return [(i, t.rstrip()) for i, t in enumerate(raw.split("\n"), 1)]


def check_steps(uc, where, line, steps, entities, trigger=None):
    """Flow of Events 공통 규칙. trigger가 있으면 첫 Step 주어도 본다"""
    streak = 0
    for k, (n, row) in enumerate(steps):
        text = row["Description"]
        if CONTROL.match(text):
            streak = 0
            continue
        actor = next((e for e in sorted(entities, key=len, reverse=True)
                      if re.match(re.escape(e) + r"[은는이가]\s", text)), None)
        is_system = bool(SYSTEM.match(text))
        is_include = bool(re.match(r"UC-\d+ .*포함한다", text))
        if not (actor or is_system or is_include):
            err(n, f"{uc} {where}: Step의 주어가 '시스템'이나 2.2의 외부 엔티티가 아니다: {text[:40]}")
        if k == 0 and trigger is not None:
            if trigger == "" and not is_system:
                err(n, f"{uc}: include/extend로 불리는 UC의 첫 Step 주어는 '시스템'이어야 한다")
            elif trigger and actor != trigger:
                err(n, f"{uc}: 첫 Step 주어가 Triggering Actor '{trigger}'가 아니다")
        streak = streak + 1 if is_system else 0
        if streak == 3:
            warn(n, f"{uc} {where}: 시스템 Step이 3개 이상 이어진다. 내부 처리를 쓰고 있지 않은지 본다")
        if DESIGN.search(text):
            warn(n, f"{uc} {where}: 설계 용어 '{DESIGN.search(text).group()}'. 밖에서 보이는 동작으로 바꾼다")


def check_use_case(uid, row, line, block, entities):
    scenarios = children(block, 5)
    listing = next((s for s in scenarios if "Scenario List" in s[1]), None)
    if not listing:
        err(line, f"{uid}: Scenario List가 없다")
        return
    listed = {r["Scenario Title"]: r["Kind"] for _, r in find(listing[2], "Scenario Title", "Kind")}
    kinds = Counter(listed.values())
    if kinds["Basic"] != 1:
        err(listing[0], f"{uid}: Basic 시나리오는 1개여야 한다 (현재 {kinds['Basic']}개)")
    for kind in kinds:
        if kind not in ("Basic", "Optional", "Exceptional"):
            err(listing[0], f"{uid}: Kind 값 '{kind}'은 쓸 수 없다")
    if not kinds["Optional"] + kinds["Exceptional"]:
        warn(listing[0], f"{uid}: 대안 시나리오가 없다")

    specs = {}
    for n, title, body in scenarios:
        if "Scenario List" in title:
            continue
        m = re.match(r"[\d.]+\s+(.+?)\s*\((Basic|Optional|Exceptional)\)$", title)
        if not m:
            err(n, f"{uid}: 시나리오 제목은 '4.1.n.k 제목 (Kind)' 형식이어야 한다: {title}")
            continue
        specs[m.group(1)] = (n, m.group(2), body)
    for title, kind in listed.items():
        if title not in specs:
            err(listing[0], f"{uid}: 목록의 '{title}' 명세가 없다")
        elif specs[title][1] != kind:
            err(specs[title][0], f"{uid}: '{title}'의 Kind가 목록과 다르다")
    for title in specs.keys() - listed.keys():
        err(specs[title][0], f"{uid}: '{title}'이 Scenario List에 없다")

    trigger = (names(row["Triggering Actor"]) or [""])[0]
    basic_numbers = {r["No"] for n, k, b in specs.values() if k == "Basic"
                     for _, r in find(after(b, "Flow of Events"), "No", "Description")}
    everything = ""
    for title, (n, kind, body) in specs.items():
        steps = find(after(body, "Flow of Events"), "No", "Description")
        text = "\n".join(t for _, t in body)
        everything += text
        if not steps:
            err(n, f"{uid} {title}: Flow of Events가 비었다")
        numbers = [r["No"] for _, r in steps]
        if numbers != [str(i) for i in range(1, len(numbers) + 1)]:
            err(n, f"{uid} {title}: Step 번호가 1부터 차례대로가 아니다")
        check_steps(uid, title, n, steps, entities, trigger if kind == "Basic" else None)
        for label in ["Pre-condition", "Post-condition"] if kind == "Basic" else ["Post-condition"]:
            rows = find(after(body, label), "Title", "조건/상황", "미충족 시 동작")
            if not rows:
                err(n, f"{uid} {title}: {label}이 비었다")
            for rn, r in rows:
                if not all(r.values()):
                    err(rn, f"{uid} {title}: {label}에 빈칸이 있다")
        if kind != "Basic":
            branch = re.search(r"\*\*분기\*\*:.*?\((\d+)\)", text)
            if not branch:
                err(n, f"{uid} {title}: '분기: 기본 시나리오 (n)에서'가 없다")
            elif branch.group(1) not in basic_numbers:
                err(n, f"{uid} {title}: 분기한 기본 시나리오 Step ({branch.group(1)})이 없다")
            ending = re.search(r"\*\*결말\*\*:\s*(?:(종료)|기본 시나리오 \((\d+)\)[으로]+ 복귀)\s*$", text, re.M)
            if not ending:
                err(n, f"{uid} {title}: 결말은 '종료' 또는 '기본 시나리오 (n)으로 복귀'여야 한다")
            elif ending.group(2) and ending.group(2) not in basic_numbers:
                err(n, f"{uid} {title}: 복귀할 기본 시나리오 Step ({ending.group(2)})이 없다")
    for actor in names(row["Triggering Actor"]) + names(row["기타 Actor"]):
        if actor not in everything:
            err(line, f"{uid}: 연결된 Actor '{actor}'가 시나리오에 한 번도 나오지 않는다")


def main(path):
    lines = load(path)
    for s in SECTIONS:
        if not section(lines, s):
            err(0, f"'{s}' 절이 없다")
    if errors:
        return

    needs = find(section(lines, "### 1.3"), "ID", "니즈")
    entity_rows = find(section(lines, "### 2.2"), "ID", "이름", "유형")
    items = find(section(lines, "### 3.1"), "ID", "구분", "항목", "외부 엔티티")
    uc_block = section(lines, "### 4.1")
    ucs = find(uc_block, "ID", "이름", "Triggering Actor", "기타 Actor", "관련 니즈")
    qa_block = section(lines, "### 4.2")
    qas = find(qa_block, "ID", "Type", "Title", "관련 UC")
    cons = find(section(lines, "### 4.3"), "ID", "구분", "제약")
    rules = find(section(lines, "### 4.4"), "ID", "규칙")
    shared = find(section(lines, "### 4.5"), "이름", "항목")
    trace = find(section(lines, "## 5."), "니즈", "유스케이스", "검증 방법")
    open_items = find(section(lines, "## 6."), "ID", "정할 것")

    for label, rows in [("1.3 니즈", needs), ("2.2 외부 엔티티", entity_rows), ("3.1 인터페이스 목록", items),
                        ("4.1 유스케이스 목록", ucs), ("4.2 품질 목록", qas), ("5 추적표", trace)]:
        if not rows:
            err(0, f"{label} 표가 비었거나 열 이름이 템플릿과 다르다")

    # ID 중복과 정의되지 않은 참조
    defined = Counter(r["ID"] for rows in (needs, entity_rows, items, ucs, qas, cons, rules, open_items) for _, r in rows)
    for i, count in defined.items():
        if not ID.fullmatch(i):
            err(0, f"ID 형식이 아니다: '{i}'")
        if count > 1:
            err(0, f"{i}가 {count}번 정의됐다")
    history = {n for n, _ in after(lines, "변경 이력")}  # 없앤 ID가 남는 곳
    seen = set()
    for n, t in lines:
        for i in ID.findall(t):
            if n not in history and i not in defined and i not in seen:
                seen.add(i)
                err(n, f"{i}를 쓰지만 " + ("6장에 없다" if i.startswith("TBD") else "정의한 표가 없다"))

    # 외부 엔티티 = Actor, 인터페이스 존재 = Association 존재
    entities = {r["이름"] for _, r in entity_rows}
    actors = set()
    for n, r in ucs:
        for a in names(r["Triggering Actor"]) + names(r["기타 Actor"]):
            actors.add(a)
            if a not in entities:
                err(n, f"{r['ID']}: Actor '{a}'가 2.2 외부 엔티티에 없다")
        if len(names(r["Triggering Actor"])) > 1:
            err(n, f"{r['ID']}: Triggering Actor가 여럿이다. Actor를 일반화하거나 UC를 나눈다")
    used = {r["외부 엔티티"] for _, r in items}
    for n, r in entity_rows:
        if r["이름"] not in actors:
            err(n, f"외부 엔티티 '{r['이름']}'가 어느 유스케이스에도 없다")
        if r["이름"] not in used:
            err(n, f"외부 엔티티 '{r['이름']}'의 인터페이스 항목이 없다")

    # 인터페이스
    specs = {(ID.search(t) or [""])[0]: (n, b) for n, t, b in children(section(lines, "### 3.2"), 4)}
    uc_text = "\n".join(t for _, t in uc_block)
    for n, r in items:
        if r["구분"] not in ("Input", "Output"):
            err(n, f"{r['ID']}: 구분은 Input 또는 Output이다")
        if r["외부 엔티티"] not in entities:
            err(n, f"{r['ID']}: 외부 엔티티 '{r['외부 엔티티']}'가 2.2에 없다")
        if f"<u>{r['항목']}" not in uc_text:
            warn(n, f"{r['ID']}: '<u>{r['항목']}</u>'이 시나리오에 나오지 않는다")
        if r["ID"] not in specs:
            err(n, f"{r['ID']}: 3.2에 명세가 없다")
            continue
        at, body = specs[r["ID"]]
        attrs = {x["속성"]: x["명세"] for _, x in find(body, "속성", "명세")}
        for a in IF_ATTRS:
            if not attrs.get(a):
                err(at, f"{r['ID']}: 빈 속성: {a}")
        for a, column in (("Name", "항목"), ("External entity", "외부 엔티티")):
            if attrs.get(a) and attrs[a] != r[column]:
                err(at, f"{r['ID']}: {a}이 3.1 목록과 다르다")
    known = {r["항목"] for _, r in items}
    for n, t in uc_block:
        for ref in re.findall(r"<u>(.*?)</u>", t):
            if ref.split(".")[0] not in known:
                err(n, f"'{ref}'가 3.1 인터페이스 목록에 없다")

    # 유스케이스
    uc_specs = {(ID.search(t) or [""])[0]: (n, b) for n, t, b in children(uc_block, 4)}
    for n, r in ucs:
        if r["ID"] in uc_specs:
            check_use_case(r["ID"], r, *uc_specs[r["ID"]], entities)
        else:
            err(n, f"{r['ID']}: 명세 절이 없다")

    # 공유 데이터
    shared_names = {r["이름"].strip("[]") for _, r in shared}
    referenced = set()
    for n, t in uc_block:
        for name in re.findall(r"\[([^\[\]]+)\](?!\()", t):
            if name not in shared_names and name not in referenced:
                err(n, f"공유 데이터 [{name}]가 4.5에 없다")
            referenced.add(name)
    for name in shared_names - referenced:
        warn(0, f"4.5의 [{name}]를 쓰는 시나리오가 없다")

    # 품질
    qa_specs = {(ID.search(t) or [""])[0]: (n, b) for n, t, b in children(qa_block, 4)}
    for n, r in qas:
        if not re.search(r"UC-\d+", r["관련 UC"]):
            err(n, f"{r['ID']}: 관련 UC가 없다")
        if r["ID"] not in qa_specs:
            err(n, f"{r['ID']}: QA 시나리오가 없다")
            continue
        at, body = qa_specs[r["ID"]]
        parts = {x["요소"]: x["내용"] for _, x in find(body, "요소", "내용")}
        for p in QA_PARTS:
            if not parts.get(p):
                err(at, f"{r['ID']}: 빈 요소: {p}")
        if parts.get("Response Measure") and not re.search(r"\d", parts["Response Measure"]):
            err(at, f"{r['ID']}: Response Measure에 수치(또는 TBD-nn)가 없다")
    for n, r in cons:
        if r["구분"] not in ("Business", "Technical"):
            err(n, f"{r['ID']}: 구분은 Business 또는 Technical이다")

    # 추적
    traced = {r["니즈"]: (n, r) for n, r in trace}
    for n, r in needs:
        if r["ID"] not in traced:
            err(n, f"{r['ID']}가 추적표에 없다")
    for n, r in trace:
        if not re.search(r"(?:UC|QA|CON|BR)-\d+", " ".join(r.values())):
            err(n, f"{r['니즈']}: 이어지는 요구사항이 없다")
        if not re.search(r"시험|시연|검사|분석", r["검증 방법"]):
            err(n, f"{r['니즈']}: 검증 방법이 없다")
    trace_text = " ".join(" ".join(r.values()) for _, r in trace)
    trace_ids = set(ID.findall(trace_text))
    for rows in (items, ucs, qas, cons, rules):
        for n, r in rows:
            if r["ID"] not in trace_ids:
                warn(n, f"{r['ID']}: 추적표에 없다. 어떤 니즈 때문에 필요한지 확인한다")
    body_ids = set(ID.findall("\n".join(t for _, t in lines[:section(lines, "## 6.")[0][0] - 1])))
    for n, r in open_items:
        if r["ID"].startswith("TBD") and r["ID"] not in body_ids:
            warn(n, f"{r['ID']}: 본문에 쓰이지 않는다")

    # 모호한 표현: 요구사항 본문만 본다
    for n, t in section(lines, "## 3.") + section(lines, "## 4."):
        for m in VAGUE.finditer(t):
            warn(n, f"모호한 표현 '{m.group()}': {t.strip()[:50]}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
    for title, found in (("오류", errors), ("경고", warnings)):
        print(f"{title} {len(found)}건")
        for line, msg in sorted(found):
            print(f"  {'L' + str(line) if line else '-'}: {msg}")
    sys.exit(1 if errors else 0)
