# 泰拉瑞亚种子分析 - 桌面版入口
# Author: SteveC-Otaku https://github.com/SteveC-Otaku | 木叶村的为多披萨店 https://space.bilibili.com/40101578
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
from seed_calc import analyze_seed, find_seed_multi_criteria, get_terrain_range, TERRAIN_TABLE


def parse_seed(raw):
    s = str(raw).strip().lstrip("0") or "0"
    try:
        n = int(s)
    except ValueError:
        return None
    if n < 0 or n > 0xFFFFFFFF:
        return None
    return n


def _display_width(s):
    return sum(2 if "\u4e00" <= c <= "\u9fff" or "\u3000" <= c <= "\u303f" else 1 for c in s)


def _pad_name(name, width):
    w = _display_width(name)
    return name + " " * (width - w) if w < width else name


def format_result(data):
    r = data["randoms"]
    lines = [
        "========== 随机数 ==========",
        f"第一随机数  {r['r1']:.6f}",
        f"第二随机数  {r['r2']:.6f}",
        f"第三随机数  {r['r3']:.6f}",
        f"第九随机数  {r['r9']:.6f}",
        "",
        "========== 发光苔藓种类 ==========",
        "世界中会生成一种发光苔藓，共有四种：粉色、蓝色、绿色、紫色。本世界是其中哪一种由种子决定。",
        "",
        "【本种子结果】" + data["moss"]["name"],
        "",
        "========== 地牢 ==========",
        data["dungeon"]["height_note"],
        data["dungeon"]["chest_note"],
        "",
        "【本种子结果】地牢颜色：" + data["dungeon"]["color"]["name"] + "。第一个上锁金箱子深度比例：" + f"{data['dungeon']['r1']:.4f}" + "。",
        "",
        "========== 第一个空岛 ==========",
        data["floating_island"]["pos_note"],
        "",
        "【本种子结果】第一个空岛水平位置比例：" + f"{data['floating_island']['position_ratio']:.4f}" + "（0=最左，1=最右）。",
        "        第一个空岛：" + ("大概率有雏翼。" if data["floating_island"]["has_fledgling_hint"] else "大概率没有雏翼。"),
    ]
    lines.extend(["", "========== 海洋 =========="])
    ocean = data["ocean"]
    lines.append("当满足条件时，会有一侧海洋呈「弗罗里达风格」（海底呈弯曲状），在左侧或右侧由种子决定。地牢所在那一侧的海洋有时会生成海洋洞穴，是否生成也由种子决定。")
    lines.append("")
    res_ocean = []
    if ocean["has_florida"]:
        res_ocean.append(f"弗罗里达风格海洋在{ocean['florida_side']}（海底是弯的）")
    else:
        res_ocean.append("无弗罗里达风格海洋")
    res_ocean.append("地牢侧海洋洞穴：会生成" if ocean["has_ocean_cave"] else "地牢侧海洋洞穴：不生成")
    lines.append("【本种子结果】" + "；".join(res_ocean) + "。")
    lines.extend([
        "",
        "========== 微光 ==========",
        data["shimmer"]["note"],
        "",
        "【本种子结果】微光在本世界内的相对位置：x 比例 " + f"{data['shimmer']['x_ratio']:.4f}" + "，y 比例 " + f"{data['shimmer']['y_ratio']:.4f}" + "。",
        "",
        "========== 困难模式 V 形邪恶与神圣带 ==========",
        data["evil_holy"]["offset_note"],
        "",
        "【本种子结果】" + data["evil_holy"]["left_right"]["desc"] + "。左侧 V 带偏移 " + f"{data['evil_holy']['left_offset']:.4f}" + "，右侧 " + f"{data['evil_holy']['right_offset']:.4f}" + "。",
        "",
        "========== 地形生成数量 ==========",
        data["terrain_counts"]["life_tree_note"],
        "",
        "【本种子结果】",
    ])
    name_col_width = 10
    num_width = 6
    sep_len = name_col_width + num_width * 3
    header_name = _pad_name("地形名称", name_col_width)
    lines.append(f"{header_name}{'最小':>{num_width}}{'最大':>{num_width}}{'当前数量':>{num_width}}")
    lines.append("-" * sep_len)
    for row in data["terrain_counts"]["rows"]:
        padded_name = _pad_name(row["name"], name_col_width)
        lines.append(f"{padded_name}{row['min']:>{num_width}}{row['max']:>{num_width}}{row['count']:>{num_width}}")
    return "\n".join(lines)


def _make_scrollable(parent):
    """在 parent 内创建可滚动区域，返回 (容器 frame, 用于 pack 的 outer frame)。"""
    outer = ttk.Frame(parent)
    canvas = tk.Canvas(outer, highlightthickness=0)
    scrollbar = ttk.Scrollbar(outer)
    inner = ttk.Frame(canvas)
    win_id = canvas.create_window((0, 0), window=inner, anchor=tk.NW)

    def _on_frame_configure(e):
        canvas.configure(scrollregion=canvas.bbox("all"))

    def _on_canvas_configure(e):
        canvas.itemconfig(win_id, width=e.width)

    inner.bind("<Configure>", _on_frame_configure)
    canvas.bind("<Configure>", _on_canvas_configure)
    canvas.configure(yscrollcommand=scrollbar.set)
    scrollbar.configure(command=canvas.yview)
    scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
    canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

    def _on_mousewheel(event):
        canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    canvas.bind("<Enter>", lambda e: canvas.bind_all("<MouseWheel>", _on_mousewheel))
    canvas.bind("<Leave>", lambda e: canvas.unbind_all("<MouseWheel>"))
    return inner, outer


AUTHOR_WATERMARK = "木叶村的维多披萨店"
ACKNOWLEDGE = "粉史莱姆"

RESULT_FOOTER = f"""
==========
感谢使用泰拉瑞亚种子分析工具
查询结果仅供参考，请以游戏内实际为准
制作者：Bilibili {AUTHOR_WATERMARK}
思路提供：Bilibili {ACKNOWLEDGE}
感谢关注
"""


def run():
    root = tk.Tk()
    root.title(f"泰拉瑞亚种子分析 - {AUTHOR_WATERMARK}")
    root.minsize(400, 300)
    root.geometry("600x680")

    size_map = {"小世界": "small", "中世界": "medium", "大世界": "large"}
    scroll_inner, scroll_outer = _make_scrollable(root)
    scroll_outer.pack(fill=tk.BOTH, expand=True, padx=8, pady=(8, 0))
    footer = ttk.Frame(root)
    footer.pack(fill=tk.X, padx=8, pady=(4, 8))
    ttk.Label(footer, text=f"UP主：{AUTHOR_WATERMARK}", font=("", 9), foreground="gray").pack(anchor=tk.E)
    ttk.Label(footer, text=f"鸣谢：{ACKNOWLEDGE}", font=("", 9), foreground="gray").pack(anchor=tk.E)
    nb = ttk.Notebook(scroll_inner)
    nb.pack(fill=tk.BOTH, expand=True)

    # ---------- 标签页1：种子 → 分析 ----------
    tab1 = ttk.Frame(nb, padding=8)
    nb.add(tab1, text="分析种子")

    ttk.Label(tab1, text="世界种子（数字）").pack(anchor=tk.W)
    seed_var = tk.StringVar()
    seed_entry = ttk.Entry(tab1, textvariable=seed_var, width=24)
    seed_entry.pack(fill=tk.X, pady=(0, 8))

    ttk.Label(tab1, text="世界大小").pack(anchor=tk.W)
    size_var = tk.StringVar(value="中世界")
    size_combo = ttk.Combobox(
        tab1, textvariable=size_var, values=list(size_map), state="readonly", width=22
    )
    size_combo.pack(fill=tk.X, pady=(0, 8))

    def on_analyze():
        seed = parse_seed(seed_var.get())
        if seed is None:
            messagebox.showerror("输入错误", "请输入有效的种子（0 到 2^32-1 的整数）")
            return
        ws = size_map.get(size_var.get().strip(), "medium")
        try:
            result = analyze_seed(seed, ws)
            out.delete("1.0", tk.END)
            out.insert(tk.END, format_result(result) + RESULT_FOOTER)
        except Exception as e:
            messagebox.showerror("错误", str(e))

    ttk.Button(tab1, text="分析种子", command=on_analyze).pack(pady=(0, 12))

    out = scrolledtext.ScrolledText(tab1, wrap=tk.WORD, height=18, width=62, font=("Consolas", 10))
    out.pack(fill=tk.BOTH, expand=True, pady=(0, 8))
    seed_entry.focus()

    # ---------- 标签页2：目标 → 种子 ----------
    tab2 = ttk.Frame(nb, padding=8)
    nb.add(tab2, text="按条件求种子")

    ttk.Label(tab2, text="世界大小").pack(anchor=tk.W)
    size_var2 = tk.StringVar(value="中世界")
    ttk.Combobox(tab2, textvariable=size_var2, values=list(size_map), state="readonly", width=22).pack(fill=tk.X, pady=(0, 8))

    terrain_names = [row[0] for row in TERRAIN_TABLE]
    level_options = ["不限制", "少", "正常", "多"]
    f_main = ttk.LabelFrame(tab2, text="各地形数量倾向（选少/正常/多；不选表示不限制）", padding=6)
    f_main.pack(fill=tk.X, pady=(0, 8))
    terrain_vars = {}
    range_labels = {}

    def _refresh_ranges(*args):
        ws = size_map.get(size_var2.get().strip(), "medium")
        for name in terrain_names:
            lo, hi = get_terrain_range(name, ws)
            range_labels[name].config(text=f"约{lo}～{hi}个")

    for name in terrain_names:
        row_f = ttk.Frame(f_main)
        row_f.pack(fill=tk.X, pady=2)
        ttk.Label(row_f, text=name, width=8, anchor=tk.W).pack(side=tk.LEFT, padx=(0, 8))
        lbl = ttk.Label(row_f, text="约—～—个", width=10)
        lbl.pack(side=tk.LEFT, padx=(0, 8))
        range_labels[name] = lbl
        var = tk.StringVar(value="不限制")
        terrain_vars[name] = var
        cbo = ttk.Combobox(row_f, textvariable=var, values=level_options, state="readonly", width=8)
        cbo.current(0)
        cbo.pack(side=tk.LEFT)
    size_var2.trace_add("write", _refresh_ranges)
    _refresh_ranges()

    f_extra = ttk.LabelFrame(tab2, text="可选：附加条件（可多选）", padding=6)
    f_extra.pack(fill=tk.X, pady=(0, 8))
    ttk.Label(f_extra, text="左侧 V 形带偏移范围（0～1）").pack(anchor=tk.W)
    f_vleft = ttk.Frame(f_extra)
    f_vleft.pack(fill=tk.X, pady=(0, 4))
    v_left_lo_var = tk.StringVar()
    v_left_hi_var = tk.StringVar()
    ttk.Label(f_vleft, text="从").pack(side=tk.LEFT, padx=(0, 4))
    ttk.Entry(f_vleft, textvariable=v_left_lo_var, width=8).pack(side=tk.LEFT, padx=(0, 8))
    ttk.Label(f_vleft, text="到").pack(side=tk.LEFT, padx=(0, 4))
    ttk.Entry(f_vleft, textvariable=v_left_hi_var, width=8).pack(side=tk.LEFT)
    ttk.Label(f_extra, text="右侧 V 形带偏移范围（0～1）").pack(anchor=tk.W)
    f_vright = ttk.Frame(f_extra)
    f_vright.pack(fill=tk.X, pady=(0, 4))
    v_right_lo_var = tk.StringVar()
    v_right_hi_var = tk.StringVar()
    ttk.Label(f_vright, text="从").pack(side=tk.LEFT, padx=(0, 4))
    ttk.Entry(f_vright, textvariable=v_right_lo_var, width=8).pack(side=tk.LEFT, padx=(0, 8))
    ttk.Label(f_vright, text="到").pack(side=tk.LEFT, padx=(0, 4))
    ttk.Entry(f_vright, textvariable=v_right_hi_var, width=8).pack(side=tk.LEFT)
    ttk.Label(f_extra, text="第一个空岛雏翼").pack(anchor=tk.W)
    fledgling_var = tk.StringVar(value="不限制")
    cbo_fledgling = ttk.Combobox(f_extra, textvariable=fledgling_var, values=["不限制", "有雏翼", "无雏翼"], state="readonly", width=22)
    cbo_fledgling.current(0)
    cbo_fledgling.pack(fill=tk.X, pady=(0, 4))
    ttk.Label(f_extra, text="弗罗里达风格海洋").pack(anchor=tk.W)
    florida_var = tk.StringVar(value="不限制")
    cbo_florida = ttk.Combobox(f_extra, textvariable=florida_var, values=["不限制", "有-左侧", "有-右侧", "无"], state="readonly", width=22)
    cbo_florida.current(0)
    cbo_florida.pack(fill=tk.X, pady=(0, 4))
    ttk.Label(f_extra, text="地牢侧海洋洞穴").pack(anchor=tk.W)
    ocean_cave_var = tk.StringVar(value="不限制")
    cbo_ocean_cave = ttk.Combobox(f_extra, textvariable=ocean_cave_var, values=["不限制", "生成", "不生成"], state="readonly", width=22)
    cbo_ocean_cave.current(0)
    cbo_ocean_cave.pack(fill=tk.X, pady=(0, 4))

    out2 = scrolledtext.ScrolledText(tab2, wrap=tk.WORD, height=10, width=62, font=("Consolas", 10))
    out2.pack(fill=tk.BOTH, expand=True, pady=(0, 8))

    def on_find_seed():
        ws = size_map.get(size_var2.get().strip(), "medium")
        terrain_levels = {}
        for name in terrain_names:
            v = terrain_vars[name].get().strip()
            if v and v != "不限制":
                terrain_levels[name] = v
        fv = fledgling_var.get().strip()
        flv = florida_var.get().strip()
        ocv = ocean_cave_var.get().strip()
        result = find_seed_multi_criteria(
            world_size=ws,
            terrain_levels=terrain_levels,
            v_left_lo=v_left_lo_var.get().strip() or None,
            v_left_hi=v_left_hi_var.get().strip() or None,
            v_right_lo=v_right_lo_var.get().strip() or None,
            v_right_hi=v_right_hi_var.get().strip() or None,
            fledgling=None if fv == "不限制" else fv,
            florida=None if flv == "不限制" else flv,
            ocean_cave=None if ocv == "不限制" else ("生成" if ocv == "生成" else False),
        )
        out2.delete("1.0", tk.END)
        if "error" in result:
            out2.insert(tk.END, "错误：" + result["error"] + RESULT_FOOTER)
        else:
            out2.insert(tk.END, f"种子：{result['seed']}\n\n{result['message']}" + RESULT_FOOTER)

    ttk.Button(tab2, text="根据目标求种子", command=on_find_seed).pack(pady=4)

    root.mainloop()


if __name__ == "__main__":
    run()
