# 📱 学习通题库 → 手机单文件刷题 App

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Platform](https://img.shields.io/badge/platform-Any%20device-lightgrey)](#)
[![Made with](https://img.shields.io/badge/made%20with-纯%20Python%20标准库-orange)](#)

把学习通网页版**已批阅的作业页面**，一键变成手机上离线可用的单文件刷题应用。

不需要 App、不需要服务器、不需要联网——一个 HTML 文件发到手机，浏览器打开就能刷。

![手机端效果](docs/screenshot.jpg)

## ✨ 特性

- 📥 **零门槛获取题库**：浏览器 `Ctrl+S` 保存作业页面即可，无需任何账号 Token 或爬虫
- 🖼️ **图片题完整保留**：梯形图、硬件组态、参数界面等题干图片自动 base64 内嵌，离线也能看
- ✅ **自动判分**：点选项立刻判对错，显示正确答案与解析
- ❌ **错题本**：答错自动记录，答对自动移出，`localStorage` 本地持久化
- 🎲 **多种练习模式**：全部混合 / 随机抽题 / 按套练习 / 错题重练
- 📦 **单文件交付**：全部题目、图片、逻辑打包进一个 HTML（200 题 ≈ 2.3 MB），微信传文件即可分发
- 🔒 **隐私安全**：不联网、不上传任何数据，做题记录只存在你自己手机的浏览器里

## 🚀 三步上手

1. 在电脑浏览器登录学习通，打开**已批阅**的作业详情页，`Ctrl+S` 保存为「网页，全部」
2. 运行打包脚本（Python 3.11+，纯标准库）：

   ```bash
   python scripts/build_plc_quiz.py 作业详情.html 作业详情_files
   python scripts/pack_plc_quiz.py
   ```

3. 把生成的 `PLC选择题总复习-手机刷题.html` 通过微信/QQ 发到手机，浏览器打开即用

> 💡 手机上建议用系统浏览器打开（微信内置浏览器清理缓存会丢错题记录）

## ⚙️ 工作原理

```
学习通作业页（已批阅）
   │  Ctrl+S 保存「网页，全部」
   ▼
作业详情.html + 作业详情_files/（本地图片）
   │  build: 解析题干/选项/正确答案/解析，图片转 base64，净化页面脚本残留
   ▼
题库 JSON
   │  pack: 注入答题逻辑，打包为单文件 HTML
   ▼
选择题刷题.html ← 手机浏览器直接打开
```

解析器针对学习通作业详情页的 DOM 结构（`questionLi` / `mark_letter` / `rightAnswerContent`），能自动识别单选题号、选项字母、正确答案；内置防御性净化，丢弃页面内嵌的脚本与样式残留，避免垃圾数据混进题库。

## 📁 目录结构

```
├── dist/
│   └── 选择题刷题.html      # 成品示例：PLC 课程 4 套题库 × 50 题
├── scripts/
│   ├── build_plc_quiz.py    # 解析保存的作业页面 → 题库 JSON
│   └── pack_plc_quiz.py     # 题库 JSON → 单文件刷题 App
└── docs/
    └── screenshot.jpg       # 手机端截图
```

`dist/` 里附带了一份做好的 PLC 电气控制选择题（200 题，含梯形图题），可直接下载体验。

## ❓ FAQ

**其他题型（多选/判断）支持吗？**
解析规则已预留选项 A–J 与答案归一化的思路，多选/判断只需在 `build_plc_quiz.py` 里放开对应分支。

**换一门课怎么用？**
同样的保存 + 两行命令，解析器按页面结构工作，与具体课程无关。

**做题记录会丢吗？**
记录存在浏览器 `localStorage`。别用微信内置浏览器打开（它清缓存比较激进），用系统浏览器最稳。

## ⚠️ 免责声明

`dist/` 中的题目内容来自个人课程学习资料，仅供学习交流使用，题目版权归原出题方所有。如有侵权请联系删除。请勿将本工具用于任何商业用途。

## 📄 License

[MIT](LICENSE)
