# 交互式文本分析 Web 应用

## 介绍

一个基于 Streamlit 的交互式文本分析 Web 应用。输入文章 URL 后，程序会自动抓取网页正文，使用 jieba 进行中文分词并统计词频，再通过 pyecharts 生成可视化图表，同时以表格形式展示词频排名。

支持的图表类型：

- 词云图
- 柱状图
- 折线图
- 饼图
- 散点图
- 雷达图
- 漏斗图

主要功能：

- 输入任意文章 URL，自动抓取网页正文（自动去除脚本和样式内容）
- jieba 分词 + 停用词过滤，统计高频词汇
- 侧边栏可选择图型，并通过滑杆过滤低频词（词频至少 1–20）
- 展示词频排名前 20 的词汇及对应词频

## 安装

需要 Python 3.8 及以上版本。

1. 克隆或下载本项目到本地，进入项目目录：

   ```bash
   cd text-analysis-web
   ```

2. （可选）创建并激活虚拟环境：

   ```bash
   python -m venv venv
   # Windows
   venv\Scripts\activate
   # macOS / Linux
   source venv/bin/activate
   ```

3. 安装依赖：

   ```bash
   pip install -r requirements.txt
   ```

   依赖包括：streamlit、requests、beautifulsoup4、jieba、pyecharts、pandas。

## 使用

在项目目录下运行：

```bash
streamlit run app.py
```

启动后浏览器会自动打开应用页面（默认地址 http://localhost:8501）。使用步骤：

1. 在「文章 URL」输入框中填入要分析的文章链接（默认是中国新闻网首页）。
2. 在左侧边栏选择图型，并拖动滑杆设置最低词频过滤。
3. 点击「开始分析」，等待抓取和分词完成。
4. 页面会显示对应的词频图表，以及词频排名表格。切换图型或调整最低词频后，图表会随之更新。

## 部署到 Streamlit Cloud（可选）

1. 将 `app.py`、`requirements.txt`、`README.md` 三个文件上传到 GitHub 仓库根目录。
2. 打开 https://share.streamlit.io ，用 GitHub 账号登录。
3. 点击「Create app」/「New app」，选择该仓库、分支（一般为 main），Main file path 填 `app.py`。
4. 点击「Deploy」，等待部署完成，即可获得一个公开访问链接。

## 项目结构

```
text-analysis-web/
├── app.py             # 应用主程序
├── requirements.txt   # Python 依赖列表
└── README.md          # 项目说明
```
