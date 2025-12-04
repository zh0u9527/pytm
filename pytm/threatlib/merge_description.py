import json

# 文件路径按需修改
THREATS_EN_PATH = "threats.json"
THREATS_ZH_PATH = "threats_zh.json"
OUTPUT_PATH = "threats_merged.json"

def load_json_list(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)  # 假设文件内容是标准 JSON array

def build_index_by_sid(items):
    """将列表按 SID 建索引，假设同一个 SID 只出现一次。"""
    index = {}
    for item in items:
        sid = item.get("SID")
        if sid is not None:
            index[sid] = item
    return index

def main():
    threats_en = load_json_list(THREATS_EN_PATH)
    threats_zh = load_json_list(THREATS_ZH_PATH)

    en_by_sid = build_index_by_sid(threats_en)

    merged = []

    for zh_item in threats_zh:
        sid = zh_item.get("SID")
        en_item = en_by_sid.get(sid, {})
        zh_desc = zh_item.get("description", "")
        en_desc = en_item.get("description", "")

        # 合并 description：中文在前，英文在括号里
        if zh_desc and en_desc:
            if '（' in zh_desc: # 防止重复加
                continue
            merged_desc = f"{zh_desc}（{en_desc}）"
        elif zh_desc:
            merged_desc = zh_desc
        else:
            merged_desc = en_desc  # 兜底

        # 以中文文件为基准构造新对象
        new_obj = dict(zh_item)
        new_obj["description"] = merged_desc

        merged.append(new_obj)

    # 保存结果
    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        json.dump(merged, f, ensure_ascii=False, indent=2)

if __name__ == "__main__":
    main()