import streamlit as st
import pandas as pd
import numpy as np
import pydeck as pdk
import time

# ================= 1. 页面基本配置 =================
st.set_page_config(
    page_title="City Brain 3D",
    page_icon="🏙️",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ================= 2. 极致暗黑赛博风格 CSS =================
st.markdown("""
<style>
    /* 全局暗黑背景 */
    .stApp { 
        background-color: #090d16; 
        color: #ecf0f1;
    }
    /* 移除顶部留白 */
    .block-container { 
        padding: 0.5rem 1rem 1rem 1rem !important; 
        max-width: 100% !important; 
    }
    /* 隐藏默认页眉 */
    header { visibility: hidden; }

    /* 炫酷标题面板 */
    .hero-title {
        font-family: 'Inter', -apple-system, sans-serif;
        font-weight: 900;
        letter-spacing: 2px;
        background: linear-gradient(120deg, #00f2ea, #007bff);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-size: 26px;
        margin-bottom: 5px;
    }
    .hero-subtitle {
        color: #64748b;
        font-size: 12px;
        letter-spacing: 1px;
        text-transform: uppercase;
        margin-bottom: 15px;
    }
    /* 侧边控制栏美化 */
    .control-panel {
        background: rgba(30, 41, 59, 0.5);
        padding: 15px;
        border-radius: 8px;
        border: 1px solid rgba(255,255,255,0.05);
    }
</style>
""", unsafe_allow_html=True)

# ================= 3. 极速震撼开屏动画逻辑 =================
if 'splashed' not in st.session_state:
    splash = st.empty()
    splash.markdown("""
    <div style="position: fixed; top: 0; left: 0; width: 100vw; height: 100vh; background: #020617; z-index: 9999; display: flex; flex-direction: column; align-items: center; justify-content: center;">
        <div style="font-size: 3rem; font-weight: 900; background: linear-gradient(120deg, #e0f2fe, #38bdf8, #00e5ff); -webkit-background-clip: text; -webkit-text-fill-color: transparent; margin-bottom: 10px; letter-spacing: 3px; text-shadow: 0 0 40px rgba(56,189,248,0.4);">
            CITY DATA BRAIN
        </div>
        <div style="font-size: 1.2rem; color: #94a3b8; letter-spacing: 6px; margin-bottom: 30px;">
            中国城市居住大数据平台
        </div>
        <div style="color: #38bdf8; font-size: 12px; letter-spacing: 1px; font-family: monospace; animation: pulse 1.5s infinite;">
            SYSTEM INITIALIZING...
        </div>
    </div>
    """, unsafe_allow_html=True)
    time.sleep(2.0)  # 震撼开屏展示2秒
    splash.empty()  # 清除开屏
    st.session_state['splashed'] = True


# ================= 4. 模拟海量核心样本数据 (发布测试用) =================
@st.cache_data
def get_mock_data():
    """生成以青岛/烟台沿海区域为核心的模拟大数据集"""
    np.random.seed(42)
    num_points = 8000

    # 模拟山东半岛核心沿海经纬度圈
    center_lon, center_lat = 120.38, 36.06
    lons = center_lon + np.random.normal(0, 0.4, num_points)
    lats = center_lat + np.random.normal(0, 0.3, num_points)

    # 越靠近海岸线/市中心，价格越高
    dist_from_center = np.sqrt((lons - center_lon) ** 2 + (lats - center_lat) ** 2)
    prices = np.maximum(8000, 45000 - dist_from_center * 40000 + np.random.normal(0, 3000, num_points))

    # 转换为 PyDeck 颜色矩阵：价格越高，颜色越倾向于橙红（暖色），低价为青绿（冷色）
    colors = []
    for p in prices:
        norm = (p - 8000) / (45000 - 8000)
        norm = max(0, min(1, norm))  # 归一化
        # 渐变色：从 青绿 [0, 242, 234] 到 橙红 [255, 90, 0]
        r = int(0 + norm * 255)
        g = int(242 - norm * 152)
        b = int(234 - norm * 234)
        colors.append([r, g, b, 160])

    df = pd.DataFrame({
        'communityName': [f'沿海示范小区-{i}期' for i in range(num_points)],
        'lon': lons,
        'lat': lats,
        'price': prices.astype(int),
        'fill_color': colors
    })
    return df


df_data = get_mock_data()

# ================= 5. 顶栏布局 =================
c_title, c_kpi1, c_kpi2, c_kpi3 = st.columns([2.5, 1, 1, 1])
with c_title:
    st.markdown('<div class="hero-title">🏙️ CITY BRAIN 3D</div>', unsafe_allow_html=True)
    st.markdown('<div class="hero-subtitle">Coastal Urban Spatial Analytics Platform</div>', unsafe_allow_html=True)

# 顶部动态数据面板
with c_kpi1:
    st.metric("📊 监控项目总数", f"{len(df_data):,} 个")
with c_kpi2:
    st.metric("💰 区域均价", f"¥{int(df_data['price'].mean()):,}/㎡")
with c_kpi3:
    st.metric("🔥 最高峰值", f"¥{int(df_data['price'].max()):,}/㎡")

st.markdown("<hr style='margin: 0rem 0 0.8rem 0; border-color: rgba(255,255,255,0.1);'>", unsafe_allow_html=True)

# ================= 6. 主体双栏布局 (1:4) =================
c_ctrl, c_map = st.columns([1, 4], gap="medium")

with c_ctrl:
    st.markdown("### 🛠️ 控制台")

    # 模式切换
    viz_mode = st.radio(
        "可视化模态",
        ["3D 晶体网格柱", "Hexagon 能量群", "实时全景热力图"],
        index=0
    )

    st.markdown("---")
    st.markdown("#### 🎚️ 渲染参数调整")

    # 动态滑块
    if viz_mode == "3D 晶体网格柱":
        radius = st.slider("网格半径 (Radius)", 50, 500, 150, step=10)
        elevation_scale = st.slider("高度系数 (Height)", 0.5, 10.0, 4.0, step=0.5)
    elif viz_mode == "Hexagon 能量群":
        radius = st.slider("蜂窝尺寸 (Hex Size)", 500, 5000, 1500, step=100)
        elevation_scale = st.slider("能量高度 (Height)", 1.0, 50.0, 15.0, step=1.0)
    else:
        radius = st.slider("热力模糊度 (Blur)", 10, 100, 40, step=5)

    st.markdown("---")
    st.caption("💡 提示：在右侧地图上按住 **Ctrl键 + 鼠标左键拖拽**（手机上用**双指旋转**），即可自由切换3D透视视角！")

# ================= 7. 3D 地图引擎渲染 =================
with c_map:
    # 默认视角锁定：倾斜角60，旋转角30，直接拉近看立体效果
    view_state = pdk.ViewState(
        longitude=df_data['lon'].mean(),
        latitude=df_data['lat'].mean(),
        zoom=9.5,
        pitch=60,
        bearing=30
    )

    # 悬浮提示框
    tooltip_html = """
        <div style="background: #0f172a; color: #fff; padding: 10px; border-radius: 6px; border: 1px solid #38bdf8; font-family: sans-serif; font-size: 12px;">
            <b style="color:#00f2ea;">{communityName}</b><br>
            坐标: [{lon}, {lat}]<br>
            评估均价: <span style="color:#ff5a00; font-weight:bold;">¥{price} /㎡</span>
        </div>
    """

    # 根据选定模式配置图层
    if viz_mode == "3D 晶体网格柱":
        layer = pdk.Layer(
            "ColumnLayer",
            data=df_data,
            get_position='[lon, lat]',
            get_elevation='price',  # 高度映射价格
            elevation_scale=elevation_scale,
            radius=radius,
            get_fill_color='fill_color',  # 颜色动态映射价格
            pickable=True,
            extruded=True,
            auto_highlight=True
        )
    elif viz_mode == "Hexagon 能量群":
        layer = pdk.Layer(
            "HexagonLayer",
            data=df_data,
            get_position='[lon, lat]',
            radius=radius,
            elevation_scale=elevation_scale,
            elevation_range=[0, 1000],
            extruded=True,
            pickable=True,
            color_range=[[0, 242, 234], [0, 123, 255], [139, 92, 246], [255, 90, 0]]  # 炫彩赛博四色跨度
        )
    else:
        layer = pdk.Layer(
            "HeatmapLayer",
            data=df_data,
            get_position='[lon, lat]',
            get_weight='price',
            radius_pixels=radius,
            intensity=1.5,
            threshold=0.05
        )
        # 热力图切换回俯视视角
        view_state.pitch = 0
        view_state.bearing = 0

    # 渲染画布
    st.pydeck_chart(
        pdk.Deck(
            layers=[layer],
            initial_view_state=view_state,
            map_style="https://basemaps.cartocdn.com/gl/dark-matter-gl-style/style.json",  # 强行锁定暗黑流光底图
            tooltip={"html": tooltip_html}
        ),
        use_container_width=True,
        height=750
    )
