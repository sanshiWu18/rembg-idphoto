# 基于 rembg 的证件照智能处理系统

参考开源项目：[rembg](https://github.com/danielgatis/rembg)（MIT 协议）

本项目在 rembg 抠图能力的基础上，扩展了以下自主实现的功能：

1. 证件照背景色替换（红 / 蓝 / 白，一次可输出多色）
2. 标准尺寸裁剪（一寸 295×413、二寸 413×579，300dpi，人像自动居中构图）
3. 批量处理（输入文件夹自动处理全部图片，模型会话复用提速）
4. 5 寸相纸排版打印图（一寸 8 张/版，二寸 3 张/版，自动排列留白）
5. 透明底抠图结果单独保存，便于二次使用

## 环境配置（CPU，无需显卡）

```
conda create -n rembg python=3.10 -y
conda activate rembg
pip install -r requirements.txt
```

首次运行会自动下载 u2net 模型（约 170MB），保存在用户目录下的模型缓存文件夹中。
如下载慢，可提前执行 `python -c "from rembg import new_session; new_session('u2net')"` 单独下载。

## 使用方法

单张图片，蓝底一寸：

```
python idphoto.py photo.jpg --color blue --size 1
```

红蓝白三色一次输出 + 排版打印图：

```
python idphoto.py photo.jpg --color all --size 1 --sheet
```

批量处理整个文件夹（二寸白底）：

```
python idphoto.py 照片文件夹 --color white --size 2 --out output
```

换轻量模型提速（精度略降）：

```
python idphoto.py photo.jpg --model u2netp
```

Windows 下配置好环境后，直接双击 `运行.bat` 即可批量处理 samples 文件夹并生成全部结果。

## 参数说明

| 参数 | 说明 | 默认 |
|---|---|---|
| input | 图片文件或文件夹 | 必填 |
| --color | blue / red / white / all，可逗号组合 | blue |
| --size | 1=一寸，2=二寸 | 1 |
| --model | u2net / u2netp / u2net_human_seg 等 | u2net |
| --sheet | 加此参数生成排版打印图 | 关 |
| --out | 输出文件夹 | output |

## 输出文件命名

- `原名_cutout.png`：透明底抠图
- `原名_1inch_blue.png`：一寸蓝底证件照
- `原名_1inch_blue_sheet.png`：对应排版打印图

## 项目结构

```
task3_rembg_idphoto/
├── idphoto.py          主程序
├── requirements.txt    依赖
├── 运行.bat            一键演示
├── samples/            测试人像
├── output/             运行结果
└── 实验报告.md          实验报告草稿
```