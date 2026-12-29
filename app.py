import re
from collections import Counter

import jieba
import requests
import streamlit as st
from bs4 import BeautifulSoup
from pyecharts import options as opts
from pyecharts.charts import (
    Bar,
    Line,
    Pie,
    Scatter,
    Radar,
    Boxplot,
    Funnel,
    WordCloud,
)
from streamlit.components.v1 import html

# ---------------------------
# 基础配置
# ---------------------------
st.set_page_config(
    page_title="网页文本分词与可视化分析",
    layout="wide",
)

STOP_WORDS = set("""
的 了 在 是 我 你 他 她 它 我们 你们 他们 这 那 就 都 也 而 及 与 或 等 中 对 为 以 于 从 把 被 让 向
和 有 不 一个 没有 什么 怎么 如何 可以 进行 通过 需要 其中 以及 但是 如果 因为 所以 因此 并且 或者
将 已 已经 会 能 能够 着 过 地 得 上 下 里 之 其 此 该 各 每 某 些 个 条 种 次 万 亿 年 月 日
http https www com cn html 文档 页面 网站 点击 登录 注册 搜索 首页 版权 所有 权利 保留 来源 编辑
""".split())

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    )
}


# ---------------------------
# 网页抓取
# ---------------------------
def fetch_text(url: str) -> str:
    try:
        response = requests.get(url, headers=HEADERS, timeout=15)
        response.raise_for_status()

        if response.apparent_encoding:
            response.encoding = response.apparent_encoding

        soup = BeautifulSoup(response.text, "html.parser")

        for tag in soup(["script", "style", "noscript", "nav", "footer", "header"]):
            tag.decompose()

        text = soup.get_text(separator="\n")
        text = re.sub(r"\s+", " ", text)
        return text.strip()

    except requests.exceptions.RequestException as e:
        st.error(f"网页请求失败：{e}")
        return ""


# ---------------------------
# 分词与词频统计
# ---------------------------
def clean_and_cut(text: str):
    text = re.sub(r"[^\u4e00-\u9fa5a-zA-Z0-9]+", " ", text)
    words = jieba.lcut(text)

    result = []
    for word in words:
        word = word.strip()

        if not word:
            continue
        if word in STOP_WORDS:
            continue
        if len(word) < 2:
            continue

        result.append(word)

    return result


def get_top_words(words, top_n=20):
    counter = Counter(words)
    return counter.most_common(top_n)


# ---------------------------
# 图表展示
# ---------------------------
def show_pyecharts(chart):
    """在 Streamlit 中展示 pyecharts 图表。"""
    chart.width = "100%"
    chart.height = "550px"

    html_content = chart.render_embed()

    html(
        html_content,
        width=None,
        height=580,
        scrolling=True,
    )


def create_wordcloud(top_words):
    chart = WordCloud()
    chart.width = "100%"
    chart.height = "550px"
    chart.add(
        "",
        top_words,
        word_size_range=[14, 80],
        shape="diamond",
    )
    chart.set_global_opts(
        title_opts=opts.TitleOpts(title="高频词词云图")
    )
    return chart


def create_bar(top_words):
    words = [item[0] for item in top_words][::-1]
    counts = [item[1] for item in top_words][::-1]

    chart = Bar()
    chart.width = "100%"
    chart.height = "550px"
    chart.add_xaxis(words)
    chart.add_yaxis("词频", counts)
    chart.set_global_opts(
        title_opts=opts.TitleOpts(title="高频词条形图"),
        xaxis_opts=opts.AxisOpts(axislabel_opts=opts.LabelOpts(rotate=45)),
    )
    return chart


def create_line(top_words):
    words = [item[0] for item in top_words]
    counts = [item[1] for item in top_words]

    chart = Line()
    chart.width = "100%"
    chart.height = "550px"
    chart.add_xaxis(words)
    chart.add_yaxis("词频", counts, is_smooth=True)
    chart.set_global_opts(
        title_opts=opts.TitleOpts(title="高频词折线图"),
        xaxis_opts=opts.AxisOpts(axislabel_opts=opts.LabelOpts(rotate=45)),
    )
    return chart


def create_pie(top_words):
    data = top_words[:10]

    chart = Pie()
    chart.width = "100%"
    chart.height = "550px"
    chart.add("", data, radius=["35%", "70%"])
    chart.set_global_opts(
        title_opts=opts.TitleOpts(title="词频饼图"),
        legend_opts=opts.LegendOpts(
            type_="scroll",
            orient="vertical",
            pos_right="5%",
        ),
    )
    chart.set_series_opts(
        label_opts=opts.LabelOpts(formatter="{b}: {d}%")
    )
    return chart


def create_scatter(top_words):
    x_data = list(range(1, len(top_words) + 1))
    y_data = [item[1] for item in top_words]

    chart = Scatter()
    chart.width = "100%"
    chart.height = "550px"
    chart.add_xaxis(x_data)
    chart.add_yaxis("词频", y_data)
    chart.set_global_opts(
        title_opts=opts.TitleOpts(title="词频散点图"),
        xaxis_opts=opts.AxisOpts(name="词语排名"),
        yaxis_opts=opts.AxisOpts(name="出现次数"),
    )
    return chart


def create_radar(top_words):
    data = top_words[:8]
    max_count = max(item[1] for item in data) if data else 1

    schema = [
        opts.RadarIndicatorItem(name=word, max_=max_count)
        for word, _ in data
    ]

    chart = Radar()
    chart.width = "100%"
    chart.height = "550px"
    chart.add_schema(schema)
    chart.add(
        "词频",
        [[count for _, count in data]],
        color="#5470C6",
    )
    chart.set_global_opts(
        title_opts=opts.TitleOpts(title="前 8 个高频词雷达图")
    )
    return chart


def create_boxplot(words):
    counter = Counter(words)
    frequencies = list(counter.values())

    # 至少保留 5 个数据点，便于箱线图绘制
    if len(frequencies) < 5:
        frequencies = frequencies + [1] * (5 - len(frequencies))

    chart = Boxplot()
    chart.width = "100%"
    chart.height = "550px"
    chart.add_xaxis(["词频分布"])
    chart.add_yaxis(
        "词频",
        chart.prepare_data([frequencies]),
    )
    chart.set_global_opts(
        title_opts=opts.TitleOpts(title="词频箱线图")
    )
    return chart


def create_funnel(top_words):
    data = top_words[:10]

    chart = Funnel()
    chart.width = "100%"
    chart.height = "550px"
    chart.add(
        "词频",
        data,
        sort_="descending",
        label_opts=opts.LabelOpts(
            position="inside",
            formatter="{b}: {c}"
        ),
    )
    chart.set_global_opts(
        title_opts=opts.TitleOpts(title="高频词漏斗图")
    )
    return chart


# ---------------------------
# Streamlit 页面
# ---------------------------
st.title("网页文本分词与词频可视化分析系统")

st.write("输入网页 URL，系统将抓取正文、分词、过滤停用词并生成多种图表。")

with st.sidebar:
    st.header("功能设置")

    url = st.text_input(
        "请输入文章 URL",
        placeholder="例如：https://example.com/news",
    )

    top_n = st.slider(
        "展示高频词数量",
        min_value=5,
        max_value=50,
        value=20,
        step=1,
    )

    chart_type = st.selectbox(
        "请选择图表类型",
        [
            "词云图",
            "条形图",
            "折线图",
            "饼图",
            "散点图",
            "雷达图",
            "箱线图",
            "漏斗图",
        ],
    )

    show_text = st.checkbox("显示抓取到的网页正文", value=False)

if st.button("开始分析"):
    if not url.strip():
        st.warning("请先输入有效的文章 URL。")
        st.stop()

    with st.spinner("正在抓取网页内容并进行分词分析……"):
        text = fetch_text(url)

    if not text:
        st.error("未获取到有效正文，请检查 URL 或网站访问权限。")
        st.stop()

    words = clean_and_cut(text)

    if not words:
        st.warning("分词结果为空，请尝试更换网页。")
        st.stop()

    top_words = get_top_words(words, top_n)

    col1, col2, col3 = st.columns(3)
    col1.metric("正文总字符数", len(text))
    col2.metric("总词数", len(words))
    col3.metric("不同词汇", len(set(words)))

    pie_col, rank_col = st.columns([3, 2])

    with pie_col:
        st.subheader("词频饼图")
        try:
            show_pyecharts(create_pie(get_top_words(words, 10)))
        except Exception as e:
            st.error(f"饼图生成失败：{e}")

    with rank_col:
        st.subheader("排名前 20")
        top20 = get_top_words(words, 20)
        st.markdown(
            "\n".join(
                f"{i}. **{word}**（{count}次）"
                for i, (word, count) in enumerate(top20, 1)
            )
        )

    if show_text:
        st.subheader("网页正文")
        st.text_area("正文内容", text[:5000], height=300)

    st.subheader(f"当前图表：{chart_type}")

    try:
        if chart_type == "词云图":
            chart = create_wordcloud(top_words)
        elif chart_type == "条形图":
            chart = create_bar(top_words)
        elif chart_type == "折线图":
            chart = create_line(top_words)
        elif chart_type == "饼图":
            chart = create_pie(top_words)
        elif chart_type == "散点图":
            chart = create_scatter(top_words)
        elif chart_type == "雷达图":
            chart = create_radar(top_words)
        elif chart_type == "箱线图":
            chart = create_boxplot(words)
        else:
            chart = create_funnel(top_words)

        show_pyecharts(chart)

    except Exception as e:
        st.error(f"图表生成失败：{e}")
        st.exception(e)

else:
    st.info("请在左侧输入 URL，并点击“开始分析”。")
