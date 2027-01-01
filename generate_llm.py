import csv, json, urllib.request

key = open(".env").read().split("=")[1].strip()

DESIGN = [
    {"項目": "被保険者番号", "必須": True,  "型": "数字",   "桁数": 10},
    {"項目": "氏名",         "必須": True,  "型": "文字列", "桁数": 30},
    {"項目": "生年月日",     "必須": True,  "型": "日付",   "桁数": 8},
    {"項目": "電話番号",     "必須": False, "型": "数字",   "桁数": 11},
]

prompt = f"""あなたは単体テスト設計者です。次の画面項目について、
正常系・異常系・境界値の単体テストケースを作成してください。

画面項目: {json.dumps(DESIGN, ensure_ascii=False)}

ルール:
- 観点は「正常系」「異常系」「境界値」のいずれか
- 必須項目には未入力の異常系を含める
- 桁数の境界値（ちょうど / +1）を含める
- 出力はJSON配列のみ。説明文は書かない
- 各要素は {{"項目": "...", "観点": "...", "入力": "...", "期待結果": "..."}} の形式
"""

body = {
    "model": "deepseek-flash",
    "messages": [{"role": "user", "content": prompt}],
}

req = urllib.request.Request(
    "https://api.deepseek.com/chat/completions",
    data=json.dumps(body).encode(),
    headers={
        "Authorization": f"Bearer {key}",
        "Content-Type": "application/json",
    },
)

result = json.loads(urllib.request.urlopen(req).read())
text = result["choices"][0]["message"]["content"]
text = text.replace("```json", "").replace("```", "").strip()
cases = json.loads(text)

seen = {}
unique = []
removed = []
for c in cases:
    key_pair = (c["項目"], str(c["入力"]).strip())
    if key_pair not in seen:
        seen[key_pair] = c
        unique.append(c)
    else:
        kept = seen[key_pair]
        if c["観点"] not in kept["観点"].split("/"):
            kept["観点"] = kept["観点"] + "/" + c["観点"]
        removed.append(c)
print(f"去重前 {len(cases)} 件 → 去重后 {len(unique)} 件，删掉 {len(removed)} 件")
for c in removed:
    print("删掉:", c["項目"], c["観点"], c["入力"], "（観点已合并到保留的那条）")
cases = unique

with open("test_cases_llm.csv", "w", newline="", encoding="utf-8-sig") as f:
    writer = csv.DictWriter(f, fieldnames=["No", "項目", "観点", "入力", "期待結果"])
    writer.writeheader()
    for i, c in enumerate(cases, start=1):
        writer.writerow({"No": f"TC-{i:03d}", **c})

print(f"合計 {len(cases)} 件を test_cases_llm.csv に出力しました")
for c in cases:
    print(c["項目"], c["観点"], c["入力"])