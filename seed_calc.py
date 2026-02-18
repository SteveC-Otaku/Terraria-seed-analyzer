# 泰拉瑞亚种子分析 - 随机数与地形规则计算
# Author: SteveC-Otaku https://github.com/SteveC-Otaku | 木叶村的为多披萨店 https://space.bilibili.com/40101578
MOD = 2147483647  # 2^31 - 1
RAND_SCALE = 2147483674  # 文档中“随机数*此数取整”用于反推种子


def seed_to_random(seed):
    s = int(seed) & 0xFFFFFFFF
    r1 = ((1121899819 * s + 1559595546) & 0xFFFFFFFF) % MOD / MOD
    r2 = ((630111683 * s + 1755192844) & 0xFFFFFFFF) % MOD / MOD
    r3 = ((1501065279 * s + 1649316166) & 0xFFFFFFFF) % MOD / MOD
    r9 = ((265679591 * s + 2099272109) & 0xFFFFFFFF) % MOD / MOD
    return {"r1": r1, "r2": r2, "r3": r3, "r9": r9}


def get_moss(r1):
    if r1 < 0.25:
        return {"name": "粉色苔藓", "interval": "[0, 0.25)"}
    if r1 < 0.5:
        return {"name": "蓝色苔藓", "interval": "[0.25, 0.5)"}
    if r1 < 0.75:
        return {"name": "绿色苔藓", "interval": "[0.5, 0.75)"}
    return {"name": "紫色苔藓", "interval": "[0.75, 1)"}


def get_dungeon(r1, r2):
    height_note = "地牢的竖直高度由「地表底层到洞穴顶层」的中间值减去一定偏移得到；随机数越大，地牢生成得越靠下（实际还会受实心物块位置影响，并非完全精确）。"
    chest_note = "第一个上锁金箱子里固定是妖刀村正；若该箱子高于地表则会变成木箱。从地牢入口到洞穴层下方约 50 格视为一段 0～1 的深度，第一个上锁金箱子落在这段里的位置比例由种子决定。"
    if r2 < 1 / 3:
        color = {"name": "蓝色", "interval": "[0, 1/3)"}
    elif r2 < 2 / 3:
        color = {"name": "绿色", "interval": "[1/3, 2/3)"}
    else:
        color = {"name": "粉色", "interval": "[2/3, 1)"}
    return {"height_note": height_note, "chest_note": chest_note, "color": color, "r1": r1}


def get_floating_island(r1, r9):
    pos_note = "第一个空岛的宝箱里必定有闪亮红气球。把世界主体（去掉两侧海滩）从左到右看作 0～1 的横向坐标，第一个空岛出现在横向上的位置比例由种子决定。"
    fledgling = r9 < 0.025
    return {"position_ratio": r1, "pos_note": pos_note, "has_fledgling_hint": fledgling, "r9": r9}


def get_ocean(r1, r2):
    has_florida = r1 < 0.25
    florida_side = "左侧" if r2 < 0.5 else "右侧" if has_florida else None
    has_ocean_cave = r1 < 1 / 3
    return {"has_florida": has_florida, "florida_side": florida_side, "has_ocean_cave": has_ocean_cave}


def get_shimmer(r1, r2):
    note = "微光只生成在丛林一侧，且在该侧靠边的约 1/9 宽度内、从地表底层到熔岩层顶的竖直范围内。它在这个区域内的横向（x）和纵向（y）相对位置由种子决定。"
    return {"note": note, "x_ratio": r2, "y_ratio": r1}


def get_evil_holy(r3, r1, r2):
    if r3 < 0.5:
        left_right = {"desc": "邪恶在左，神圣在右", "interval": "[0, 0.5)"}
    else:
        left_right = {"desc": "神圣在左，邪恶在右", "interval": "[0.5, 1)"}
    offset_note = "两条 V 形带相对世界中心会有横向偏移：偏移值越大，带子越靠近地图中心。左侧带的偏移由第一随机数决定，右侧带的偏移由第二随机数决定。"
    return {"left_right": left_right, "left_offset": r1, "right_offset": r2, "offset_note": offset_note}


def _terrain_count(r, min_val, max_val):
    return int((max_val + 1 - min_val) * r + min_val)


def get_terrain_counts(r1, r2, r3, size_idx):
    table = [
        ("湖", [3, 4, 6], [5, 8, 11], r1),
        ("生命树群", [0, 0, 0], [2, 3, 4], r1),
        ("沙丘", [1, 1, 2], [2, 3, 4], r1),
        ("蜂巢", [6, 8, 11], [8, 12, 16], r1),
        ("大理石", [4, 9, 16], [8, 18, 32], r1),
        ("地下小屋", [35, 80, 140], [40, 92, 160], r1),
        ("暗影宝箱", [10, 15, 20], [15, 22, 30], r2),
        ("地下宝箱", [35, 80, 140], [40, 92, 160], r3),
    ]
    life_tree_note = "每种地形在本世界中的生成数量在最小～最大之间，由种子决定。生命树群内可能有 1～7 棵生命树；若按公式算出生命树群为 0，且满足条件时，会强制至少生成 1 个生命树群。"
    rows = []
    for name, min_list, max_list, r in table:
        min_val, max_val = min_list[size_idx], max_list[size_idx]
        count = _terrain_count(r, min_val, max_val)
        if name == "生命树群" and count == 0 and r2 < 0.5:
            count = 1
        rows.append({"name": name, "min": min_val, "max": max_val, "count": count})
    return {"rows": rows, "life_tree_note": life_tree_note}


def analyze_seed(seed, world_size):
    randoms = seed_to_random(seed)
    r1, r2, r3, r9 = randoms["r1"], randoms["r2"], randoms["r3"], randoms["r9"]
    idx = 0 if world_size == "small" else 1 if world_size == "medium" else 2
    return {
        "randoms": randoms,
        "moss": get_moss(r1),
        "dungeon": get_dungeon(r1, r2),
        "floating_island": get_floating_island(r1, r9),
        "ocean": get_ocean(r1, r2),
        "shimmer": get_shimmer(r1, r2),
        "evil_holy": get_evil_holy(r3, r1, r2),
        "terrain_counts": get_terrain_counts(r1, r2, r3, idx),
    }


def random_to_seed(r, which):
    """根据第 which(1/2/3) 个随机数反推种子。r 应在 [0, 1) 内。"""
    r = max(0.0, min(r, 1.0 - 1e-9))
    n = int(r * RAND_SCALE) % MOD
    if which == 1:
        return (n * 1796695469 + 1821612595) % MOD
    if which == 2:
        return (n * 1891800662 + 140945351) % MOD
    if which == 3:
        return (n * 1610885040 + 587487227) % MOD
    raise ValueError("which 只能为 1、2、3")


TERRAIN_TABLE = [
    ("湖", [3, 4, 6], [5, 8, 11], 1),
    ("生命树群", [0, 0, 0], [2, 3, 4], 1),
    ("沙丘", [1, 1, 2], [2, 3, 4], 1),
    ("蜂巢", [6, 8, 11], [8, 12, 16], 1),
    ("大理石", [4, 9, 16], [8, 18, 32], 1),
    ("地下小屋", [35, 80, 140], [40, 92, 160], 1),
    ("暗影宝箱", [10, 15, 20], [15, 22, 30], 2),
    ("地下宝箱", [35, 80, 140], [40, 92, 160], 3),
]

# 少/正常/多 对应随机数区间（用于筛选种子）
TERRAIN_LEVEL_RANGES = {"少": (0.0, 1.0 / 3), "正常": (1.0 / 3, 2.0 / 3), "多": (2.0 / 3, 1.0)}


def count_to_r(count, terrain_name, size_idx):
    """由地形名称与目标数量反推需要的随机数。若数量超出该地形范围则返回 None。"""
    for name, min_list, max_list, rand_idx in TERRAIN_TABLE:
        if name != terrain_name:
            continue
        min_val, max_val = min_list[size_idx], max_list[size_idx]
        if not (min_val <= count <= max_val):
            return None
        r = (count - min_val + 0.5) / (max_val + 1 - min_val)
        return max(0.0, min(r, 1.0 - 1e-9))
    return None


def count_to_r_interval(count, terrain_name, size_idx):
    """由地形名称与目标数量得到满足该数量的随机数区间 (r_min, r_max)，用于在区间内搜索满足雏翼等条件的种子。"""
    for name, min_list, max_list, rand_idx in TERRAIN_TABLE:
        if name != terrain_name:
            continue
        min_val, max_val = min_list[size_idx], max_list[size_idx]
        if not (min_val <= count <= max_val):
            return None
        span = max_val + 1 - min_val
        r_min = (count - min_val) / span
        r_max = (count - min_val + 1) / span
        r_min = max(0.0, min(r_min, 1.0 - 1e-9))
        r_max = max(0.0, min(r_max, 1.0))
        return (r_min, r_max)
    return None


FLEDGLING_THRESH = 0.025  # 第九随机数 < 此值则第一个空岛大概率有雏翼


def find_seed_from_target(world_size, based_on, target_r=None, terrain_name=None, target_count=None, offset_value=None, fledgling=None):
    """
    根据目标求种子。
    based_on: 1/2/3 表示以第一/二/三随机数为依据。
    fledgling: None 不限制；"yes" 要求有雏翼(r9<0.025)；"no" 要求无雏翼(r9>=0.025)。有区间时可搜索满足条件的种子。
    返回 {"seed", "r_used", "message"} 或 {"error": "..."}。
    """
    def _has(v):
        return v is not None and str(v).strip() != ""

    def _check_fledgling(seed, want_yes):
        r9 = seed_to_random(seed)["r9"]
        has_f = r9 < FLEDGLING_THRESH
        return (has_f == want_yes, has_f)

    size_idx = 0 if world_size == "small" else 1 if world_size == "medium" else 2
    r = None
    r_interval = None
    if _has(target_r):
        try:
            r = float(str(target_r).strip())
        except (TypeError, ValueError):
            return {"error": "随机数格式无效，应为 0～1 之间的小数"}
        if not (0 <= r < 1):
            return {"error": "随机数应在 0～1 之间"}
    elif _has(terrain_name) and _has(target_count):
        try:
            count = int(str(target_count).strip())
        except (TypeError, ValueError):
            return {"error": "目标数量应为整数"}
        tname = str(terrain_name).strip()
        r = count_to_r(count, tname, size_idx)
        if r is None:
            i = _idx(tname)
            mn, mx = TERRAIN_TABLE[i][1][size_idx], TERRAIN_TABLE[i][2][size_idx]
            return {"error": f"「{terrain_name}」在当前世界大小下的数量范围为 {mn}～{mx}，请检查输入"}
        r_interval = count_to_r_interval(count, tname, size_idx)
    elif _has(offset_value) and based_on in (1, 2):
        try:
            r = float(str(offset_value).strip())
        except (TypeError, ValueError):
            return {"error": "偏移值应为 0～1 之间的小数"}
        if not (0 <= r <= 1):
            return {"error": "偏移值应在 0～1 之间"}
    else:
        return {"error": "请填写：随机数、或地形名称+目标数量、或偏移值（仅限第一/第二随机数）"}
    if r is None:
        return {"error": "无法从输入得到有效随机数"}

    want_fledgling = None
    if fledgling in ("yes", "有雏翼", "有"):
        want_fledgling = True
    elif fledgling in ("no", "无雏翼", "无"):
        want_fledgling = False

    seed = random_to_seed(r, based_on)
    randoms = seed_to_random(seed)
    r1, r2, r3, r9 = randoms["r1"], randoms["r2"], randoms["r3"], randoms["r9"]
    has_f = r9 < FLEDGLING_THRESH

    final_r = r
    if want_fledgling is not None:
        if has_f == want_fledgling:
            pass
        elif r_interval is not None:
            r_lo, r_hi = r_interval
            n_try = 500
            for i in range(n_try):
                rr = r_lo + (r_hi - r_lo) * (i + 0.5) / n_try
                rr = max(0.0, min(rr, 1.0 - 1e-9))
                s = random_to_seed(rr, based_on)
                ok, hf = _check_fledgling(s, want_fledgling)
                if ok:
                    seed = s
                    final_r = rr
                    randoms = seed_to_random(seed)
                    r1, r2, r3, r9 = randoms["r1"], randoms["r2"], randoms["r3"], randoms["r9"]
                    has_f = hf
                    break
            else:
                pass

    msg = f"以第{['一','二','三'][based_on-1]}随机数 {final_r:.6f} 反推得到种子。该种子下第一随机数={r1:.6f}，第二={r2:.6f}，第三={r3:.6f}。"
    msg += "\n第一个空岛：" + ("大概率有雏翼。" if has_f else "大概率没有雏翼。")
    if want_fledgling is not None and has_f != want_fledgling:
        msg += "\n（未在区间内找到满足雏翼条件的种子，以上为最接近目标的结果。）"

    return {
        "seed": seed,
        "r_used": final_r,
        "r1": r1, "r2": r2, "r3": r3,
        "message": msg,
    }


def _idx(terrain_name):
    for i, (name, _, _, _) in enumerate(TERRAIN_TABLE):
        if name == terrain_name:
            return i
    return 0


def get_terrain_range(terrain_name, world_size):
    """返回该地形在当前世界大小下的数量范围 (min, max)。"""
    size_idx = 0 if world_size == "small" else 1 if world_size == "medium" else 2
    for name, min_list, max_list, _ in TERRAIN_TABLE:
        if name == terrain_name:
            return (min_list[size_idx], max_list[size_idx])
    return (0, 0)


def _parse_float_range(lo_str, hi_str):
    """解析范围字符串，返回 (lo, hi) 或 None（表示未填或无效）。"""
    def _f(s):
        if s is None or str(s).strip() == "":
            return None
        try:
            return float(str(s).strip())
        except ValueError:
            return None
    lo, hi = _f(lo_str), _f(hi_str)
    if lo is None and hi is None:
        return None
    if lo is None:
        lo = 0.0
    if hi is None:
        hi = 1.0
    lo, hi = max(0.0, min(lo, 1.0)), max(0.0, min(hi, 1.0))
    if lo > hi:
        lo, hi = hi, lo
    return (lo, hi)


def _counts_from_randoms(r1, r2, r3, size_idx):
    """根据 r1,r2,r3 和世界大小返回各地形数量 {地形名: 数量}。"""
    out = {}
    for name, min_list, max_list, rand_idx in TERRAIN_TABLE:
        r = (r1, r2, r3)[rand_idx - 1]
        min_val, max_val = min_list[size_idx], max_list[size_idx]
        c = _terrain_count(r, min_val, max_val)
        if name == "生命树群" and c == 0 and r2 < 0.5:
            c = 1
        out[name] = c
    return out


def _intersect_ranges(ranges):
    """多个 (lo, hi) 求交集，返回 (lo, hi) 或 None。"""
    if not ranges:
        return (0.0, 1.0)
    lo, hi = 0.0, 1.0
    for a, b in ranges:
        lo = max(lo, a)
        hi = min(hi, b)
    return (lo, hi) if lo < hi else None


def find_seed_multi_criteria(world_size, terrain_levels, v_left_lo=None, v_left_hi=None, v_right_lo=None, v_right_hi=None, fledgling=None, florida=None, ocean_cave=None):
    """
    多条件求种子。terrain_levels: {地形名: "少"|"正常"|"多"}，可不填。可选：V带范围、雏翼、弗罗里达海洋、海洋洞穴。
    返回 {"seed", "message"} 或 {"error": "..."}。
    """
    def _has(v):
        return v is not None and str(v).strip() != ""

    size_idx = 0 if world_size == "small" else 1 if world_size == "medium" else 2
    levels = {}
    for name, level_str in (terrain_levels or {}).items():
        if not _has(level_str):
            continue
        s = str(level_str).strip()
        if s in TERRAIN_LEVEL_RANGES:
            levels[name] = s

    r1_ranges = []
    r2_ranges = []
    r3_ranges = []
    r1_sources = []
    r2_sources = []
    r3_sources = []

    for name, rand_idx in [(r[0], r[3]) for r in TERRAIN_TABLE]:
        if name not in levels:
            continue
        lo, hi = TERRAIN_LEVEL_RANGES[levels[name]]
        label = f"{name}={levels[name]}"
        if rand_idx == 1:
            r1_ranges.append((lo, hi))
            r1_sources.append(label)
        elif rand_idx == 2:
            r2_ranges.append((lo, hi))
            r2_sources.append(label)
        else:
            r3_ranges.append((lo, hi))
            r3_sources.append(label)
    v_left = _parse_float_range(v_left_lo, v_left_hi)
    v_right = _parse_float_range(v_right_lo, v_right_hi)
    if v_left:
        r1_ranges.append(v_left)
        r1_sources.append("左侧V形带偏移范围")
    if v_right:
        r2_ranges.append(v_right)
        r2_sources.append("右侧V形带偏移范围")
    if florida in ("left", "有-左侧", "左侧"):
        r1_ranges.append((0.0, 0.25))
        r2_ranges.append((0.0, 0.5))
        r1_sources.append("弗罗里达风格海洋=有-左侧")
        r2_sources.append("弗罗里达风格海洋=有-左侧")
    elif florida in ("right", "有-右侧", "右侧"):
        r1_ranges.append((0.0, 0.25))
        r2_ranges.append((0.5, 1.0))
        r1_sources.append("弗罗里达风格海洋=有-右侧")
        r2_sources.append("弗罗里达风格海洋=有-右侧")
    elif florida in ("none", "无"):
        r1_ranges.append((0.25, 1.0))
        r1_sources.append("弗罗里达风格海洋=无")
    if ocean_cave in (True, "生成", "有"):
        r1_ranges.append((0.0, 1.0 / 3))
        r1_sources.append("地牢侧海洋洞穴=生成")
    elif ocean_cave in (False, "不生成", "无"):
        r1_ranges.append((1.0 / 3, 1.0))
        r1_sources.append("地牢侧海洋洞穴=不生成")

    r1_interval = _intersect_ranges(r1_ranges)
    r2_interval = _intersect_ranges(r2_ranges)
    r3_interval = _intersect_ranges(r3_ranges)
    if r1_interval is None or r2_interval is None or r3_interval is None:
        lines = ["当前条件组合无交集，以下选项之间存在冲突："]
        if r1_interval is None and r1_sources:
            lines.append("冲突项（第一随机数）：" + "、".join(r1_sources))
        if r2_interval is None and r2_sources:
            lines.append("冲突项（第二随机数）：" + "、".join(r2_sources))
        if r3_interval is None and r3_sources:
            lines.append("冲突项（第三随机数）：" + "、".join(r3_sources))
        lines.append("提示：请从上述冲突项中取消或改选其中至少一项后再试。")
        return {"error": "\n".join(lines)}

    want_fledgling = None
    if fledgling in ("yes", "有雏翼", "有"):
        want_fledgling = True
    elif fledgling in ("no", "无雏翼", "无"):
        want_fledgling = False

    r1_lo, r1_hi = r1_interval
    n_try = 2500
    for i in range(n_try):
        rr = r1_lo + (r1_hi - r1_lo) * (i + 0.5) / n_try
        rr = max(0.0, min(rr, 1.0 - 1e-9))
        seed = random_to_seed(rr, 1)
        randoms = seed_to_random(seed)
        r1, r2, r3, r9 = randoms["r1"], randoms["r2"], randoms["r3"], randoms["r9"]
        if r1 < r1_lo - 1e-6 or r1 >= r1_hi + 1e-6:
            continue
        if r2_interval and (r2 < r2_interval[0] or r2 > r2_interval[1]):
            continue
        if r3_interval and (r3 < r3_interval[0] or r3 > r3_interval[1]):
            continue
        if want_fledgling is not None and (r9 < FLEDGLING_THRESH) != want_fledgling:
            continue
        got = _counts_from_randoms(r1, r2, r3, size_idx)
        for name, level in levels.items():
            rand_idx = next(r[3] for r in TERRAIN_TABLE if r[0] == name)
            r_val = (r1, r2, r3)[rand_idx - 1]
            lo, hi = TERRAIN_LEVEL_RANGES[level]
            if r_val < lo or r_val >= hi:
                break
        else:
            has_florida = r1 < 0.25
            florida_side = "左侧" if r2 < 0.5 else "右侧" if has_florida else ""
            has_cave = r1 < 1 / 3
            msg = "按所填条件筛选得到种子。"
            msg += f"\n该种子下：第一随机数={r1:.6f}，第二={r2:.6f}，第三={r3:.6f}。"
            msg += "\n第一个空岛：" + ("大概率有雏翼。" if r9 < FLEDGLING_THRESH else "大概率没有雏翼。")
            msg += "\n弗罗里达风格海洋：" + (f"有，在{florida_side}" if has_florida else "无") + "。"
            msg += "\n地牢侧海洋洞穴：" + ("会生成。" if has_cave else "不生成。")
            return {"seed": seed, "message": msg}
    return {"error": "未找到同时满足所有条件的种子，请放宽部分条件"}
