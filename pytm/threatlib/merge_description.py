import json

# 文件路径按需修改
THREATS_EN_PATH = "threats.en.json"
THREATS_ZH_PATH = "threats.zh.json"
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
        zh_example = zh_item.get("example", "")
        en_example = en_item.get("example", "")

        zh_mitigations = zh_item.get("mitigations", "")
        en_mitigations = en_item.get("mitigations", "")

        zh_details = zh_item.get("details", "")
        en_details = en_item.get("details", "")

        zh_prerequisites = zh_item.get("prerequisites", "")
        en_prerequisites = en_item.get("prerequisites", "")

        # 合并 description：中文在前，英文在括号里
        if zh_example and en_example:
            # if '（' in zh_example: # 防止重复加
            #     continue
            merged_example = f"{zh_example}（{en_example}）"
        # elif zh_example:
        #     merged_details = zh_example
        else:
            merged_example = zh_example  # 兜底

        if zh_mitigations and en_mitigations:
            merged_mitigations = f"{zh_mitigations}（{en_mitigations}）"
        # elif zh_mitigations:
        #     merged_mitigations = zh_mitigations
        else:
            merged_mitigations = zh_mitigations

        if zh_details and en_details:
            merged_details = f"{zh_details}（{en_details}）"
        else:
            merged_details = zh_details

        if zh_prerequisites and en_prerequisites:
            merged_prerequisites = f"{zh_prerequisites}（{en_prerequisites}）"
        else:
            merged_prerequisites = zh_prerequisites


        # 以中文文件为基准构造新对象
        new_obj = dict(zh_item)
        new_obj["example"] = merged_example
        new_obj["mitigations"] = merged_mitigations
        new_obj["details"] = merged_details
        new_obj["prerequisites"] = merged_prerequisites



        merged.append(new_obj)

    # 保存结果
    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        json.dump(merged, f, ensure_ascii=False, indent=2)

if __name__ == "__main__":
    main()