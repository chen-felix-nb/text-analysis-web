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
        # 【联动突出】selected 是表格里点选的词（没点时为 None）
        # 每个扇区单独建 PieItem，才能给单个扇区设置不同的样式：
        #   is_selected：这个扇区是不是被选中的那个，是就往外弹出
        #   opacity（不透明度）：选中扇区=1 完全不透明；其他扇区=0.18 变淡
        #                        没点选时全部=1，饼图正常显示
        #   border_width / font_size / font_weight：选中扇区白边更粗、标签更大更粗
        items = [opts.PieItem(
            name=w, value=n, is_selected=(w == selected),
            itemstyle_opts=opts.ItemStyleOpts(
                opacity=1 if (selected is None or w == selected) else 0.18,
                border_color="#fff", border_width=3 if w == selected else 1),
            label_opts=opts.LabelOpts(
                formatter="{b}: {c}", font_size=16 if w == selected else 12,
                font_weight="bold" if w == selected else "normal"),
        ) for w, n in data]
        # selected_mode="single"：开启"单选扇区"模式（一次只能选中一个）
        # 这是关键开关——不开它，上面 is_selected 写了也不生效，扇区不会弹出
        # selected_offset=28：选中扇区往外弹出的距离（像素），越大弹得越明显
        c.add("", items, center=["50%", "42%"], radius=["0%", "62%"],
              selected_mode="single", selected_offset=28)
        # emphasis：鼠标悬停到扇区上时扇区放大（is_scale），多一层交互反馈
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

st.set_page_config(page_title="交互式文本分析 Web 应用", layout="wide")
# 压缩页面上下间距，让图和表同屏不用滚
# 字体栈指定微软雅黑/宋体，机房电脑缺默认字体时标题汉字也能正常显示
st.markdown("""<style>
html,body,h1,h2,h3,p,button,input,select,textarea,label{
  font-family:"Microsoft YaHei","微软雅黑",SimSun,"宋体","PingFang SC","Noto Sans CJK SC",sans-serif!important}
.block-container{padding-top:4.5rem;padding-bottom:0}
h1{font-size:1.6rem!important;padding:0.6rem 0 0.3rem!important;line-height:1.6!important;overflow:visible!important}
h3{font-size:1.1rem!important;padding:0.2rem 0!important}
</style>""", unsafe_allow_html=True)
# 标题中文，靠加大顶部间距+行高避免机房电脑字体裁切
st.title("交互式文本分析 Web 应用")
col_url, col_btn = st.columns([6, 1])
with col_url:
    url = st.text_input("文章 URL", "https://www.chinanews.com.cn/", label_visibility="collapsed")
with col_btn:
    go = st.button("开始分析", use_container_width=True)
kind = st.sidebar.selectbox("选择图型", ["词云图","柱状图","折线图","饼图","散点图","雷达图","漏斗图"])
min_freq = st.sidebar.slider("过滤低频词（词频至少）", 1, 20, 2)

if go or "counter" not in st.session_state:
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
        # 图先占个位置（st.empty），等下面表格点选结果出来后再把图画进去，
        # 这样页面上图在上、表在下，但画图时已经知道用户点了哪个词
        # 左右分栏：左边图、右边表，同屏可见，点词不用上下滚
        total = sum(st.session_state.counter.values())
        m1, m2, m3 = st.columns(3)
        m1.metric("总词数", total); m2.metric("不同词汇", len(st.session_state.counter))
        m3.metric("最高频词", f"{data[0][0]}（{data[0][1]}次）")
        col_chart, col_table = st.columns([3, 1.6])
        df = pd.DataFrame({"排名": range(1, len(data)+1), "词汇": [w for w, c in data],
                           "词频": [c for w, c in data], "占比": [c/total*100 for w, c in data]})
        # selection_mode="single-cell"：点表格任意一个单元格就选中
        #   （不用打勾框，直接点那一行就行）
        # on_select="rerun"：点选后页面自动重新运行一遍，
        #   新一轮就能根据选中的词重画饼图，实现表格→饼图联动
        with col_table:
            st.subheader(f"词频排名前 {len(data)}")
            # row_height=28 行高压小、height 固定，20 行一屏放下
            event = st.dataframe(df, use_container_width=True, height=390, row_height=26, hide_index=True,
                                 column_config={"排名": st.column_config.NumberColumn(width=45),
                                                "词汇": st.column_config.TextColumn(width=80),
                                                "词频": st.column_config.NumberColumn(width=55),
                                                "占比": st.column_config.ProgressColumn(format="%.1f%%", min_value=0, max_value=max(c/total*100 for w, c in data))},
                                 on_select="rerun", selection_mode="single-cell", key="word_table")
            st.download_button("下载词频 CSV", df.to_csv(index=False).encode("utf-8-sig"),
                               "word-frequency.csv", "text/csv", use_container_width=True)
        # event.selection.cells 是点选的单元格列表，格式 [(行号, 列名), ...]
        # 取第一个的行号，到 data 里找出对应的词，传给饼图做突出显示
        cells = event.selection.cells if event and event.selection else []
        selected = data[cells[0][0]][0] if cells else None
        with col_chart:
            components.html(chart(kind, data, selected).render_embed(), height=440)
