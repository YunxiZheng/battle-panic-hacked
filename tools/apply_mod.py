#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""对已脱壳的 Battle Panic SWF 应用两项修改：

  1) 主城升级价格 1000/250、1000/250、1500/400  ->  1/1、1/1、1/1
  2) 采集倍率数组 [1, 1.5, 2.15, 3]            ->  [1.5, 2.25, 3.225, 4.5]

做法：借助 JPEXS FFDec 把 SWF 转成 XML（指令以十六进制保存在 codeBytes 属性里），
做等长字节码替换，并在主 ABC 的 double 常量池末尾追加 2.25 / 3.225 / 4.5，
最后 -xml2swf 回编译。

用法：
  python apply_mod.py <已脱壳.swf> <输出.swf> <ffdec.jar 路径>
"""
import os
import subprocess
import sys
import tempfile

# pushshort 1000 / 250  ->  pushshort 1 + nop，长度不变
COST_1000_250_FROM = "25e80725fa01"
COST_1000_250_TO = "250102250102"
# pushshort 1500 / 400 ->  pushshort 1 + nop
COST_1500_400_FROM = "25dc0b259003"
COST_1500_400_TO = "250102250102"
# pushbyte 1; pushdouble 1.5; pushdouble 2.15; pushbyte 3; newarray 4
ARRAY_FROM = "24012f0a2f4324035604"
# pushdouble 1.5(0x0a); pushdouble 2.25(0x48); pushdouble 3.225(0x49); pushdouble 4.5(0x4a)
ARRAY_TO = "2f0a2f482f492f4a5604"


def run_ffdec(jar: str, *args: str) -> None:
    cmd = ["java", "-Xmx6g", "-jar", jar] + list(args)
    print("$", " ".join(cmd))
    subprocess.run(cmd, check=True)


def main() -> None:
    if len(sys.argv) != 4:
        print(__doc__)
        raise SystemExit(1)
    src, dst, jar = sys.argv[1], sys.argv[2], sys.argv[3]

    work = tempfile.mkdtemp(prefix="bpmod_")
    xml = os.path.join(work, "game.xml")
    run_ffdec(jar, "-swf2xml", src, xml)
    print("XML 大小：%.1f MB" % (os.path.getsize(xml) / 1024 / 1024))

    with open(xml, "r", encoding="utf-8", newline="") as f:
        text = f.read()

    checks = [(COST_1000_250_FROM, 2), (COST_1500_400_FROM, 1), (ARRAY_FROM, 1)]
    for pat, expect in checks:
        n = text.count(pat)
        if n != expect:
            raise SystemExit("模式 %s 出现 %d 次，预期 %d 次，SWF 可能不是 1.4 版" % (pat, n, expect))

    text = text.replace(COST_1000_250_FROM, COST_1000_250_TO)
    text = text.replace(COST_1500_400_FROM, COST_1500_400_TO)
    text = text.replace(ARRAY_FROM, ARRAY_TO)

    # 主 ABC 是第二个 constant_double 块，在它末尾追加三个 double
    marker = "</constant_double>"
    first = text.find(marker)
    second = text.find(marker, first + 1)
    if second < 0:
        raise SystemExit("没找到第二个 constant_double 块")
    insert = (
        "            <item>2.25</item>\n"
        "            <item>3.225</item>\n"
        "            <item>4.5</item>\n"
        "          "
    )
    text = text[:second] + insert + text[second:]

    mod_xml = os.path.join(work, "game_mod.xml")
    with open(mod_xml, "w", encoding="utf-8", newline="") as f:
        f.write(text)

    run_ffdec(jar, "-xml2swf", mod_xml, dst)
    print("完成：%s（%d 字节）" % (dst, os.path.getsize(dst)))


if __name__ == "__main__":
    main()
