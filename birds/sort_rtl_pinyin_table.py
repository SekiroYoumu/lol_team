import sys
from pypinyin import lazy_pinyin


def parse_records(file_path: str):
    rows = []
    with open(file_path, 'r', encoding='utf-8') as f:
        for ln in f:
            if ln.startswith('鸟种'):
                parts = ln.rstrip('\n').split('\t')
                if len(parts) >= 4:
                    cn = parts[2].strip()
                    en = parts[3].strip()
                    key = tuple(reversed(lazy_pinyin(cn)))
                    rows.append((cn, en, key))
    return rows


def main():
    src = r'd:\python\birds\aboutbirds_lifelist_20251010_214952.txt'
    out = r'd:\python\birds\birds_sorted.tsv'
    rows = parse_records(src)
    rows.sort(key=lambda x: x[2])
    with open(out, 'w', encoding='utf-8', newline='\n') as f:
        f.write('中文名\t英文名\n')
        for cn, en, _ in rows:
            f.write(f'{cn}\t{en}\n')
    print(f'已生成: {out}')


if __name__ == '__main__':
    main()