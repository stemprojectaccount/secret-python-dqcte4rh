import pandas as pd, json, re
from pathlib import Path

files_years = {
    '2008-2009': '2008-2009.xlsx',
    '2009-2010': '2009-2010.xlsx',
    '2010-2011': '2010-2011.xlsx',
    '2011-2012': '2011-2012.xlsx',
    '2012-2013': '2012-2013.xlsx',
    '2013-2014': '2013-2014.xlsx',
    '2014-2015': '2014-2015.xlsx',
    '2015-2016': '2015-2016.xlsx',
    '2019-2020': '2019-2020.xlsx',
    '2021-2022': '2021-2022.xlsx',
    '2022-2023': '2022-2023.xlsx',
    '2023-2024': '2023-2024.xlsx',
    '2024-2025': '2024-2025.xlsx'
}

def read_students(file_path):
    df = pd.read_excel(file_path)
    df = df.fillna("")
    cols = list(df.columns)
    while len(cols) < 4: cols.append("")
    col_names = [c.lower() for c in cols]
    def find_col(keywords):
        for i, c in enumerate(col_names):
            for k in keywords:
                if k in c:
                    return cols[i]
        return None
    name_col = find_col(['họ', 'tên', 'name']) or cols[0]
    class_col = find_col(['lớp', 'class']) or cols[1]
    ach_col = find_col(['thành tích', 'achievement', 'giải']) or cols[2]
    score_col = find_col(['điểm', 'score']) or cols[3]

    out = []
    for _, r in df.iterrows():
        out.append({
            "name": str(r[name_col]).strip(),
            "class": str(r[class_col]).strip(),
            "achievement": str(r[ach_col]).strip(),
            "score": str(r[score_col]).strip()
        })
    return out

studentsData = {}
for year, path in files_years.items():
    try:
        studentsData[year] = read_students(path)
    except Exception as e:
        print(f"Lỗi đọc {year}: {e}")

def group_label(year):
    y1 = int(year.split('-')[0])
    if 2008 <= y1 <= 2010: return "// ===== 2008–2010 ====="
    if 2010 < y1 <= 2015: return "// ===== 2010–2015 ====="
    if 2015 < y1 <= 2020: return "// ===== 2015–2020 ====="
    return "// ===== 2020–2025 ====="

lines = ['<script>', 'const studentsData = {']
last_group = ''
for year in sorted(studentsData.keys()):
    g = group_label(year)
    if g != last_group:
        lines.append(f'    {g}')
        last_group = g
    js_array = json.dumps(studentsData[year], ensure_ascii=False, indent=8)
    lines.append(f'    "{year}": {js_array},')
lines.append('};')
lines.append('</script>')

Path("studentsData.html").write_text("\n".join(lines), encoding="utf-8")
print("✅ Đã tạo file studentsData.html thành công.")
