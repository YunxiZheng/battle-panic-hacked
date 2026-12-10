# Battle Panic 修改版（Hacked）

《Battle Panic》（Ninja Kiwi / Kaiparasoft，2012，v1.4）的逆向修改版，复刻当年流行的“修改版”体验：

- **主城升级只要 1 金币 + 1 木头**（三级升级全部如此）
- **资源采集速度 ×1.5**（金币、木材通用，随工具等级同步放大）

游戏本体是 800×620 的 AS3 Flash 游戏，仓库内自带 [Ruffle](https://ruffle.rs/) 播放器，**下载解压即可离线游玩**，不需要安装 Flash。

![标题界面](截图/标题界面.png)

## 改了什么

| 项目 | 原版 | 修改版 |
| --- | --- | --- |
| 主城 1→2 级 | 1000 金币 + 250 木头 | **1 金币 + 1 木头** |
| 主城 2→3 级 | 1000 金币 + 250 木头 | **1 金币 + 1 木头** |
| 主城 3→4 级 | 1500 金币 + 400 木头 | **1 金币 + 1 木头** |
| 采集倍率（工具 Lv1–4） | 1 / 1.5 / 2.15 / 3 | **1.5 / 2.25 / 3.225 / 4.5** |

采集速率公式：

```
每次采集量 = 基础值(1) × 工具等级倍率数组[工具等级-1] × 资源点系数 × 加速技能倍率
```

把倍率数组整体 ×1.5，即可在**所有工具等级**下稳定获得 1.5 倍采集速度。

反编译确认（FFDec 导出）：

```actionscript
this.TOWN_HALL_UPGRADE_COSTS = [new §7=§(1,1),new §7=§(1,1),new §7=§(1,1)];
this.§#+§ = [1.5,2.25,3.225,4.5];
```

![主城升级成功](截图/主城升级成功.png)

## 怎么玩

### 方式 A：桌面版（推荐，离线）

双击 **`开始游戏（桌面版）.bat`**。内置 `ruffle/ruffle.exe`，首次运行会在同目录生成 `data/`（配置、缓存、存档）。

也可以把 `BattlePanic-Hacked.swf` 直接拖到 `ruffle/ruffle.exe` 上。

### 方式 B：网页版

双击 **`启动网页版.bat`**（需要 Python）：在 `127.0.0.1:8777` 起本地服务器并自动打开浏览器，自带 Ruffle wasm，离线可用。

### 方式 C：直接下载

在 [Releases](../../releases) 里下载 `BattlePanic-Hacked.zip`（含桌面版 + 网页版 + 说明 + 截图）。

### 开始游戏时

1. 顶部出现 `Not connected to Ninja Kiwi / Connect / Close` 时点 **Close**（原版联机 API 已失效）；
2. 点 **Play as Guest**，在随后弹出的本地存档提示里再点一次 **Play as Guest**；
3. 选难度（NORMAL）→ 点地图关卡 → 卷轴里的 **PLAY**。

## 逆向与修改过程

1. **取文件**：FlashMuseum 存档页背后的 SWF（10.5 MB）。
2. **脱壳**：该 SWF 由 **MochiCrypt 3.2c** 加壳——载荷最后 32 字节是 RC4 密钥，前 128 KB 先 RC4 再 zlib 压缩；按 `mochicrypt.Preloader.finish()` 的算法解出真正的游戏 SWF（12 MB，686 个 AS3 类）。脚本见 `tools/decrypt_mochicrypt.py`。
3. **定位**：`battlePanic.Shared` 中的 `TOWN_HALL_UPGRADE_COSTS`（三级升级价格）和 `§#+§`（工具等级采集倍率数组）；二者分别被 `battlePanic.§[E§.TownHall` 与 `battlePanic.§%X§` 使用。
4. **打补丁**：用 JPEXS FFDec 导出 XML（每条指令以十六进制保存在 `codeBytes`），做**等长**替换（`pushshort 1000` → `pushshort 1` + `nop`，不改变指令偏移），并在常量池末尾追加 `2.25 / 3.225 / 4.5` 三个 double，最后 `-xml2swf` 回编译。脚本见 `tools/apply_mod.py`。
5. **验证**：Ruffle 0.8.0 实机跑通“教程 → 采集 → 兵营 → 4 步兵 → 第一波防守”；主城在只有 133 金币、90 木头时悬停约 1 秒即升级成功（原版价格远不够），采集时 `+N` 跳字明显变快。

## 目录结构

```
.
├─ BattlePanic-Hacked.swf      修改后的游戏本体
├─ 开始游戏（桌面版）.bat
├─ 启动网页版.bat
├─ 说明.md                     详细说明（改动、玩法、逆向过程）
├─ ruffle/                     Ruffle 0.8.0 桌面播放器
├─ web/                        本地网页版（index.html + game.swf + Ruffle wasm）
├─ 截图/                        实机截图
└─ tools/                      脱壳 / 打补丁脚本（可复现本次修改）
```

## 复现修改

```bash
# 1) 需要 JDK 与 JPEXS FFDec（https://github.com/jindrapetrik/jpexs-decompiler）
# 2) 脱壳
python tools/decrypt_mochicrypt.py battle-panic-hacked.swf decrypted.swf
# 3) 打补丁
python tools/apply_mod.py decrypted.swf patched.swf /path/to/ffdec.jar
```

`tools/apply_mod.py` 会校验三处特征字节串的出现次数（2 / 1 / 1），版本不符会直接报错，不会产出错误的 SWF。

## 汉化与单位图鉴（v1.1）

- **汉化**：升级树全部升级项的名称与描述（含精英升级 3 项、锁定提示）、12 个关卡与 3 个自由关卡的标题/简介/目标、关卡中途弹窗（目标完成、新目标、援军、补给、任务失败等）均已中文化；主菜单 Home/Help、游戏标题、Login/Play as Guest 按需求保留英文。
- **单位图鉴**：网页版关卡选择界面左侧、Home 上方新增「图鉴」书签；包含我方步兵/弓箭手/骑兵（Lv.1–4）与敌方绿皮/红皮/巨型兽人的立绘、定位标签、简介，并且每一级都有独立立绘、定位标签、简述与数值（血量/攻击力/移动速度/射程/造价）。数值直接取自 `CharacterFactory` 的角色定义。
- **语言切换**：网页版图鉴右下角 `English` 按钮可在中文 / 英文游戏版本间切换；桌面版提供中文与英文两个启动器。

![单位图鉴](截图/图鉴.png)

## 版权与免责声明

- 《Battle Panic》版权归 **Ninja Kiwi / Kaiparasoft** 所有，本仓库仅出于个人怀旧与技术研究目的存档与修改，**请勿用于商业用途**。
- 仓库内 `ruffle/`、`web/ruffle/` 为 [Ruffle](https://ruffle.rs/)（MIT / Apache-2.0），已保留其许可证文件。
- 若版权方认为本仓库内容不妥，请开 Issue，我会尽快删除相关文件。

## 单位图鉴与汉化（v1.1）

- **汉化**：升级树名称/描述、关卡标题/简介/目标、中途弹窗全部中文；主菜单与标题按要求保留英文。
- **图鉴**：网页版关卡选择界面左侧、Home 上方新增「图鉴」书签；含我方步兵/弓箭手/骑兵（Lv.1–4）与敌方绿皮/红皮/巨型兽人的立绘与血量/攻击/速度/造价，可切换等级。
- **语言切换**：图鉴右下角 English 按钮切换中/英版本（网页版）；桌面版提供中文/英文两个启动器。
