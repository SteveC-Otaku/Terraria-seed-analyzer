# 泰拉瑞亚种子分析 / Terraria Seed Analyzer

**Author / 作者：** [SteveC-Otaku](https://github.com/SteveC-Otaku)（GitHub）｜[木叶村的为多披萨店](https://space.bilibili.com/40101578)（Bilibili）

根据《泰拉瑞亚》世界种子计算随机数及多种地形与结构特征，支持按条件筛选种子。

Analyzes Terraria world seeds: computes RNG values and terrain/structure features, with optional seed search by criteria.

---

## 运行方式 / How to Run

- **环境**：Python 3，需带 Tkinter（一般安装 Python 时已包含）。
- **命令**：在项目目录下执行 `python main.py`。
- **打包为 exe**：双击 `build_exe.bat`，或执行 `pyinstaller 泰拉瑞亚种子分析.spec`，生成文件在 `dist` 目录。

---

## 功能说明 / Features

- **单种子分析**：输入种子后得到该种子的随机数（r1/r2/r3/r9）、发光苔藓种类、地牢颜色与金箱深度、第一个空岛位置与雏翼概率、海洋弗罗里达风格与洞穴、微光位置、困难模式 V 形邪恶/神圣带、地形生成数量等。
- **按条件搜种子**：可设定多项条件（如地牢颜色、苔藓种类、空岛是否有雏翼等），在指定种子范围内搜索满足条件的种子。

---

## 文件说明 / Files

| 文件 | 说明 |
|------|------|
| `main.py` | 桌面界面入口，调用 `seed_calc` 做分析与搜索 |
| `seed_calc.py` | 种子→随机数及各项规则的计算逻辑 |
| `requirements.txt` | 依赖（主要为打包 exe 用的 PyInstaller；直接运行仅需 Python 标准库） |
| `build_exe.bat` | 一键打包为单文件、无控制台 exe |
| `泰拉瑞亚种子分析.spec` | PyInstaller 配置，用于自定义打包 |

---

## 下载 / Download

发布包（Release）仅包含 **exe** 与 **README** 即可，用户解压后运行 exe、查看说明。

若不想自己运行 Python，可从 [Releases](https://github.com/SteveC-Otaku/Terraria-seed-analyzer/releases) 下载已打包的 exe。

For pre-built exe, see [Releases](https://github.com/SteveC-Otaku/Terraria-seed-analyzer/releases). Release zip can contain only the exe and this README.
