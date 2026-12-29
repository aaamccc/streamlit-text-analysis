# 网页文本分词与词频可视化分析系统

基于 **Streamlit + jieba + pyecharts** 的文本分析 Web 应用：输入任意文章 URL，自动抓取正文、中文分词、过滤停用词，并生成多种交互式可视化图表。

## ✨ 功能特性

- 🔍 **网页正文抓取**：requests + BeautifulSoup 自动提取正文，剔除脚本/样式/导航等噪声标签，自动识别页面编码
- ✂️ **中文分词**：jieba 精确模式分词，内置 100+ 常用停用词过滤
- 📊 **词频统计**：Top-N 高频词表格（N 可调 5~50），正文总字符数 / 有效词语数 / 不同词语数三项指标
- 📈 **八种可视化图表**（pyecharts 交互式渲染）：
  | 图表 | 说明 |
  |---|---|
  | 词云图 | 高频词钻石形词云 |
  | 条形图 | 高频词词频横向对比 |
  | 折线图 | 词频平滑趋势 |
  | 饼图 | 前 10 高频词占比环形图 |
  | 散点图 | 词语排名 × 词频分布 |
  | 雷达图 | 前 8 高频词多维对比 |
  | 箱线图 | 全体词频分布五数概括 |
  | 漏斗图 | 高频词降序漏斗 |

## 🛠 技术栈

Python 3 · Streamlit · jieba · requests · BeautifulSoup4 · pyecharts (ECharts)

## 📁 目录结构

```
.
├── app.py            # 应用主程序（抓取 / 分词 / 统计 / 图表 / 页面）
├── requirements.txt  # 依赖清单
└── README.md         # 项目说明
```

## 💻 本地运行

```bash
pip install -r requirements.txt
streamlit run app.py
```

浏览器访问 http://localhost:8501 即可使用。

## ☁️ Streamlit Cloud 部署

1. 将本仓库推送至 GitHub 公开仓库
2. 打开 [Streamlit Community Cloud](https://share.streamlit.io/)，使用 GitHub 账号登录
3. 点击 **New app** → 选择本仓库、分支 `main`、主文件 `app.py`
4. 点击 **Deploy**，等待云端自动安装 `requirements.txt` 依赖并启动
5. 部署完成后获得公开访问链接：

   **在线演示：<https://app-text-analysis-hfov9tggvxaqfdrsozzraj.streamlit.app/>**

## 📖 使用说明

1. 左侧边栏输入文章 URL（中文新闻、博客等文字密集的页面效果最佳）
2. 拖动滑块选择展示的高频词数量，下拉框选择图表类型
3. 点击 **开始分析**，查看指标、高频词表格与图表
4. 勾选「显示抓取到的网页正文」可查看前 5000 字原文

## ⚠️ 说明

- 部分网站有反爬限制，若抓取失败请更换 URL
- 图表由 pyecharts 渲染，依赖公共 CDN 加载 ECharts 脚本，首次打开图表需联网
