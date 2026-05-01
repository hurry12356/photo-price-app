# 📸 拍照比价助手

基于视觉大模型的拍照比价工具。拍张商品照片，AI 自动识别并生成淘宝、京东、拼多多、抖音的搜索链接，一键比价。

## 功能特点

- 📷 拍照识别商品
- 🏷️ 支持手动修改品牌
- 🔗 一键跳转多平台搜索
- ⌨️ 支持手动输入搜索

## 技术栈

- 后端：Python + Flask
- 视觉识别：智谱 GLM-4V-Plus
- 前端：HTML/CSS/JavaScript
- 图片处理：Pillow

## 快速开始

```bash
pip install flask flask-cors requests pillow
python app.py