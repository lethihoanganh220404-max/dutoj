"""Doc lai dataset CodeContests, lay nhan goc (cf_tags) cho cac bai trong data.json,
gan vao 17 chu de cua Nguyen. Chi doc, khong ghi database."""
import json, re, sys
from collections import Counter
from datasets import load_dataset

# Nhan goc CodeContests -> ma chu de cua Nguyen
MAP = {
    'number theory': 'sohoc', 'math': 'sohoc',
    'strings': 'xau', 'string suffix structures': 'xau', 'hashing': 'xau',
    'sortings': 'sapxep',
    'binary search': 'chatnhiphan', 'ternary search': 'chatnhiphan',
    'two pointers': 'haicontro',
    'data structures': 'ctdl', 'dsu': 'ctdl',
    'combinatorics': 'tohop', 'probabilities': 'tohop',
    'greedy': 'thamlam',
    'brute force': 'quaylui', 'bitmasks': 'quaylui',
    'dp': 'qhd',
    'divide and conquer': 'cayphandoan',
    'graphs': 'dothi', 'dfs and similar': 'dothi',
    'shortest paths': 'duongdi',
    'trees': 'cay',
    'flows': 'luong', 'graph matchings': 'luong',
}

def clean_name(s):
    s = re.sub(r"^\d+_[A-Z]\d*\.\s*", "", s).strip()
    return (s or "Untitled")[:100]

def topics_of(tags, rating):
    out = []
    for t in tags:
        m = MAP.get(t)
        if m and m not in out:
            out.append(m)
    if 'implementation' in tags:
        m = 'coban' if rating <= 900 else 'mang'
        if m not in out:
            out.append(m)
    return out

items = json.load(open('data.json', encoding='utf-8'))
cua_ta = {int(it['code'][2:]): it for it in items}
max_i = max(cua_ta)
print('So bai:', len(cua_ta), '| dong dataset can doc toi:', max_i, flush=True)

ds = load_dataset("deepmind/code_contests", split="train", streaming=True)
ds = ds.remove_columns(["solutions", "incorrect_solutions", "generated_tests",
                        "untranslated_description"])

kq, lech_ten, lech_diem = {}, [], []
for i, r in enumerate(ds):
    if i > max_i:
        break
    it = cua_ta.get(i)
    if it is None:
        continue
    tags = [t for t in r["cf_tags"] if t]
    if clean_name(r["name"]) != it["name"]:
        lech_ten.append((it["code"], it["name"], clean_name(r["name"])))
    if r["cf_rating"] != it["cf_rating"]:
        lech_diem.append((it["code"], it["cf_rating"], r["cf_rating"]))
    kq[it["code"]] = {"name": it["name"], "tags": tags,
                      "topics": topics_of(tags, r["cf_rating"])}
    if len(kq) % 200 == 0:
        print('  ... da lay %d bai (dong %d)' % (len(kq), i), flush=True)

json.dump(kq, open('scripts/nhan_17.json', 'w', encoding='utf-8'),
          ensure_ascii=False, indent=1)

print('\n=== KIEM TRA GHEP ===')
print('Tim lai duoc: %d / %d bai' % (len(kq), len(cua_ta)))
print('Lech TEN :', len(lech_ten), lech_ten[:3])
print('Lech DIEM:', len(lech_diem), lech_diem[:3])

dem = Counter(t for v in kq.values() for t in v['topics'])
print('\n=== SO BAI MOI CHU DE ===')
for t in ['coban','sohoc','mang','xau','sapxep','chatnhiphan','haicontro','ctdl',
          'tohop','thamlam','quaylui','qhd','cayphandoan','dothi','duongdi','cay','luong']:
    print('  %-12s %4d' % (t, dem.get(t, 0)))
khong = sum(1 for v in kq.values() if not v['topics'])
print('\nBai khong thuoc chu de nao:', khong)
