# 交互式文本分析 Web 应用
# pip install streamlit requests beautifulsoup4 jieba pyecharts pandas
# streamlit run app.py
import re
from collections import Counter
import jieba, pandas as pd, requests, streamlit as st
import streamlit.components.v1 as components
from bs4 import BeautifulSoup
from pyecharts import options as opts
from pyecharts.charts import Bar, Funnel, Line, Pie, Radar, Scatter, WordCloud
from pyecharts.globals import CurrentConfig

CurrentConfig.ONLINE_HOST = "https://cdn.jsdelivr.net/gh/pyecharts/pyecharts-assets@master/assets/v5/"
STOP = set("的了在是和与或也都就而及对为以于之中上下个这那有我们他们可以一个进行通过已经将".split()) | {"the","a","an","and","of","to","in","is","for","on"}

def fetch(url):  # 抓取网页正文
    r = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=10)
    r.encoding = r.apparent_encoding
    soup = BeautifulSoup(r.text, "html.parser")
    for t in soup(["script", "style"]):
        t.decompose()
    return soup.get_text(strip=True)

def count(text):  # jieba分词统计词频
    text = re.sub(r"[^\u4e00-\u9fa5a-zA-Z0-9]", " ", text)
    words = [w.lower() for w in jieba.cut(text)]
    words = [w for w in words if len(w) >= 2 and w not in STOP and not w.isdigit()]
    return Counter(words)

def chart(kind, data, selected=None):  # data=[(词,词频),...] selected=表格点选的词
    words, counts = [w for w, c in data], [c for w, c in data]
    if kind == "词云图":
        c = WordCloud(); c.add("", data, word_size_range=[14, 70])
    elif kind == "饼图":
        c = Pie()
        # 选中扇区弹出(selected)+不透明，其他扇区变淡，突出效果一眼可见
        items = [opts.PieItem(
            name=w, value=n, is_selected=(w == selected),
            itemstyle_opts=opts.ItemStyleOpts(
                opacity=1 if (selected is None or w == selected) else 0.18,
                border_color="#fff", border_width=3 if w == selected else 1),
            label_opts=opts.LabelOpts(
                formatter="{b}: {c}", font_size=16 if w == selected else 12,
                font_weight="bold" if w == selected else "normal"),
        ) for w, n in data]
        # selected_mode 必须开，否则 is_selected 不生效、扇区不会弹出
        c.add("", items, center=["50%", "42%"], radius=["0%", "62%"],
              selected_mode="single", selected_offset=28)
        c.set_series_opts(emphasis_opts=opts.EmphasisOpts(is_scale=True))
    elif kind == "漏斗图":
        c = Funnel(); c.add("", data)
    elif kind == "雷达图":
        top = data[:8]; c = Radar()
        c.add_schema(schema=[opts.RadarIndicatorItem(name=w, max_=max(counts)) for w, _ in top])
        c.add("词频", [[n for _, n in top]])
    else:
        c = {"柱状图": Bar, "折线图": Line, "散点图": Scatter}[kind]()
        c.add_xaxis(words); c.add_yaxis("词频", counts)
        c.set_global_opts(xaxis_opts=opts.AxisOpts(axislabel_opts=opts.LabelOpts(rotate=30)))
    # 标题在左上、图例移到下方滚动显示，避免标题与图例重叠
    c.set_global_opts(title_opts=opts.TitleOpts(title="词频" + kind, pos_top="2%", pos_left="2%"),
                      legend_opts=opts.LegendOpts(pos_bottom="0%", pos_left="center", type_="scroll"))
    return c

st.title("交互式文本分析 Web 应用")
url = st.text_input("文章 URL", "https://www.chinanews.com.cn/")
kind = st.sidebar.selectbox("选择图型", ["词云图","柱状图","折线图","饼图","散点图","雷达图","漏斗图"])
min_freq = st.sidebar.slider("过滤低频词（词频至少）", 1, 20, 2)

if st.button("开始分析") or "counter" not in st.session_state:
    try:
        with st.spinner("抓取并分词中..."):
            st.session_state.counter = count(fetch(url))
    except Exception as e:
        st.error(f"抓取失败：{e}")

if "counter" in st.session_state:
    data = [(w, c) for w, c in st.session_state.counter.most_common() if c >= min_freq][:20]
    if not data:
        st.warning("过滤后没词了，把最低词频调小")
    else:
        chart_box = st.empty()  # 先占位，拿到表格点选后再画图联动
        st.subheader(f"词频排名前 {len(data)}")
        df = pd.DataFrame(data, columns=["词汇", "词频"]); df.index += 1
        # 点单元格直接选中（无打勾框），饼图对应扇区突出
        event = st.dataframe(df, use_container_width=True,
                             on_select="rerun", selection_mode="single-cell", key="word_table")
        cells = event.selection.cells if event and event.selection else []
        selected = data[cells[0][0]][0] if cells else None
        with chart_box:
            components.html(chart(kind, data, selected).render_embed(), height=560)
