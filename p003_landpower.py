import streamlit as st
import pandas as pd
import numpy as np
from mesa import Agent, Model
from mesa.time import RandomActivation
from mesa.space import MultiGrid
from mesa.datacollection import DataCollector
import matplotlib.pyplot as plt
import matplotlib.colors as mcolors
from matplotlib.collections import LineCollection
import random
import time

# --- 配置绘图风格 ---
plt.rcParams['font.sans-serif'] = ['SimHei', 'Arial']  # 尝试兼容中文
plt.rcParams['axes.unicode_minus'] = False

# ==========================================
# 1. 核心类定义：Agent 与 Model (保持逻辑不变)
# ==========================================

class TerrainCell(Agent):
    def __init__(self, pos, model, terrain_type):
        super().__init__(pos, model)
        self.pos = pos
        self.terrain_type = terrain_type 
        self.has_railway = False         
        self.owner = None                

    def step(self):
        pass

class EmpireAgent(Agent):
    def __init__(self, unique_id, model, empire_type, rail_efficiency):
        super().__init__(unique_id, model)
        self.empire_type = empire_type 
        self.rail_efficiency = rail_efficiency 
        # 陆权初始资源稍多，模拟重资产启动资金
        self.resources = 150 if empire_type == "Land Power" else 100 
        
    def step(self):
        current_cell = self.model.grid.get_cell_list_contents([self.pos])[0]
        
        # 标记领土 & 获得收益
        if current_cell.owner != self.empire_type:
            current_cell.owner = self.empire_type
            self.resources += 2 

        # 行为逻辑
        if self.empire_type == "Land Power":
            self.land_power_logic(current_cell)
        else:
            self.sea_power_logic(current_cell)

    def land_power_logic(self, current_cell):
        # 没路必须修路
        if not current_cell.has_railway:
            if self.resources >= 5:
                current_cell.has_railway = True
                self.resources -= 5
                return # 本回合修路
            else:
                return 
        
        # 效率为0时的保护逻辑
        if self.rail_efficiency <= 0.1:
            move_cost = 9999
        else:
            move_cost = 1 / self.rail_efficiency 
        
        self.resources -= move_cost
        self.expand_territory(prefer_inland=True)

    def sea_power_logic(self, current_cell):
        is_rimland = current_cell.terrain_type in ['Ocean', 'Rimland']
        move_cost = 1 if is_rimland else 10 # 深入内陆成本高
        self.resources -= move_cost
        
        if self.resources < 10 and not is_rimland:
            self.retreat_to_coast()
        else:
            self.expand_territory(prefer_inland=False)

    def expand_territory(self, prefer_inland):
        neighbors = self.model.grid.get_neighborhood(self.pos, moore=True, include_center=False)
        possible_steps = []
        
        for pos in neighbors:
            cell = self.model.grid.get_cell_list_contents([pos])[0]
            if self.empire_type == "Land Power":
                if not cell.has_railway: possible_steps.append(pos)
                elif cell.owner != "Land Power": possible_steps.append(pos)
            else:
                if cell.terrain_type == 'Rimland' and cell.owner != "Sea Power": possible_steps.append(pos)
                elif cell.owner != "Sea Power": possible_steps.append(pos)
        
        if not possible_steps: possible_steps = neighbors
        new_position = self.random.choice(possible_steps)
        self.model.grid.move_agent(self, new_position)

    def retreat_to_coast(self):
        # 简单的撤退算法：向远离中心的方向移动
        neighbors = self.model.grid.get_neighborhood(self.pos, moore=True, include_center=False)
        center_x, center_y = self.model.grid.width // 2, self.model.grid.height // 2
        best_pos = self.pos
        max_dist = -1
        for pos in neighbors:
            dist = (pos[0] - center_x)**2 + (pos[1] - center_y)**2
            if dist > max_dist:
                max_dist = dist
                best_pos = pos
        self.model.grid.move_agent(self, best_pos)

class LandPowerModel(Model):
    def __init__(self, width=20, height=20, rail_tech=2.0, logistics_investment=50):
        self.grid = MultiGrid(width, height, torus=False)
        self.schedule = RandomActivation(self)
        self.current_id = 0
        self.rail_tech = rail_tech
        
        center_x, center_y = width // 2, height // 2
        radius = width // 2.5
        
        for x in range(width):
            for y in range(height):
                dist = np.sqrt((x - center_x)**2 + (y - center_y)**2)
                t_type = 'Heartland' if dist < radius else 'Rimland'
                cell = TerrainCell((x, y), self, t_type)
                self.grid.place_agent(cell, (x, y))

        # 陆权多点开花
        start_positions = [(center_x, center_y), (center_x+1, center_y), (center_x-1, center_y), (center_x, center_y+1)]
        for pos in start_positions:
            land_agent = EmpireAgent(self.next_id(), self, "Land Power", rail_tech)
            land_agent.resources = logistics_investment * 2 
            self.grid.place_agent(land_agent, pos)
            self.schedule.add(land_agent)

        # 海权从角落出发
        corners = [(0, 0), (width-1, height-1), (0, height-1), (width-1, 0)]
        for pos in corners: 
            sea_agent = EmpireAgent(self.next_id(), self, "Sea Power", rail_tech)
            sea_agent.resources = logistics_investment 
            self.grid.place_agent(sea_agent, pos)
            self.schedule.add(sea_agent)

        self.datacollector = DataCollector(
            model_reporters={
                "Railways": lambda m: sum([1 for c, (x, y) in m.grid.coord_iter() for a in c if isinstance(a, TerrainCell) and a.has_railway]),
                "Land_Territory": lambda m: sum([1 for c, (x, y) in m.grid.coord_iter() for a in c if isinstance(a, TerrainCell) and a.owner == "Land Power"]),
                "Sea_Territory": lambda m: sum([1 for c, (x, y) in m.grid.coord_iter() for a in c if isinstance(a, TerrainCell) and a.owner == "Sea Power"]),
            }
        )

    def next_id(self):
        self.current_id += 1
        return self.current_id

    def step(self):
        self.datacollector.collect(self)
        self.schedule.step()
        if self.schedule.steps % 10 == 0:
            self.spawn_new_units()

    def spawn_new_units(self):
        current_agents = list(self.schedule.agents)
        for agent in current_agents:
            if isinstance(agent, EmpireAgent) and agent.resources > 120:
                agent.resources -= 50
                new_agent = EmpireAgent(self.next_id(), self, agent.empire_type, self.rail_tech)
                neighbors = self.grid.get_neighborhood(agent.pos, moore=True, include_center=False)
                empty_pos = random.choice(neighbors)
                self.grid.place_agent(new_agent, empty_pos)
                self.schedule.add(new_agent)

# ==========================================
# 2. 辅助函数：优化版绘图 (加入连线与性能优化)
# ==========================================

def plot_logistics_map(model):
    """
    绘制陆权与海权的分布图。
    优化：使用 LineCollection 绘制连续的铁路网。
    """
    width, height = model.grid.width, model.grid.height
    map_data = np.zeros((width, height))
    rail_matrix = np.zeros((width, height))
    
    # 提取数据
    for content, (x, y) in model.grid.coord_iter():
        for cell in content:
            if isinstance(cell, TerrainCell):
                if cell.owner == "Land Power": map_data[x][y] = 1
                elif cell.owner == "Sea Power": map_data[x][y] = 2
                if cell.has_railway: rail_matrix[x][y] = 1

    fig, ax = plt.subplots(figsize=(5, 5))
    
    # 1. 绘制领土底色 (转置以匹配Mesa坐标系: x水平, y垂直)
    # Mesa: (0,0) is bottom-left. Matplotlib imshow with origin='lower' expects [y][x] or needs transpose.
    # We used map_data[x][y]. imshow displays [row][col]. 
    # To map x to horizontal (col) and y to vertical (row), we should plot map_data.T
    cmap = mcolors.ListedColormap(['#f0f0f0', '#ffcccc', '#cceeff']) # 灰, 红, 蓝
    ax.imshow(map_data.T, cmap=cmap, interpolation='nearest', origin='lower')
    
    # 2. 绘制铁路连线 (Visual Optimization)
    lines = []
    # 遍历网格，如果相邻两格都有铁路，则画线连接
    for x in range(width):
        for y in range(height):
            if rail_matrix[x][y] == 1:
                # 检查右边
                if x + 1 < width and rail_matrix[x+1][y] == 1:
                    lines.append([(x, y), (x+1, y)])
                # 检查上边
                if y + 1 < height and rail_matrix[x][y+1] == 1:
                    lines.append([(x, y), (x, y+1)])
    
    # 使用 LineCollection 批量绘制，性能极高
    lc = LineCollection(lines, colors='#5c3a21', linewidths=1.5, alpha=0.8)
    ax.add_collection(lc)
    
    # 3. 绘制铁路节点 (稍微加一点点作为枢纽)
    rail_x, rail_y = np.where(rail_matrix == 1)
    # 注意：scatter(x, y) -> x是横坐标
    ax.scatter(rail_x, rail_y, c='#5c3a21', marker='s', s=10, alpha=0.9, zorder=2)
    
    ax.set_xlim(-0.5, width-0.5)
    ax.set_ylim(-0.5, height-0.5)
    ax.set_title(f"Logistics Network (Step {model.schedule.steps})")
    ax.set_xticks([])
    ax.set_yticks([])
    
    return fig

# ==========================================
# 3. Streamlit UI 主程序
# ==========================================

st.set_page_config(layout="wide", page_title="P003: 陆权论与物流")

# --- 侧边栏 Logo & 官网链接 ---
try:
    st.sidebar.image("https://assets.zyrosite.com/cdn-cgi/image/format=auto,w=768,fit=crop,q=95/1evUiS818YahKfZE/pythonlogo2-AfiMET3ydIQjjfId.png", width=100)
except:
    # 如果图片加载失败，显示一个占位文本
    st.sidebar.markdown("**[Python Strategic Lab]**")

# 🟢 新增：可点击跳转的官网链接 (使用 Markdown 语法)
# 我加了 "###" 将其做成小标题样式，并加了 emoji 增加辨识度
st.sidebar.markdown("### [🔗 Python历史战略实验室](https://www.pystrategylab.com)")

st.sidebar.markdown("---") # 加一条分割线，更美观

st.sidebar.markdown("### 🚂 P003: 陆权论 (Land Power)")

st.sidebar.markdown("---")
st.sidebar.info("**核心隐喻**：麦金德心脏地带理论 vs 现代物流基础设施")

# 参数控制
rail_efficiency = st.sidebar.slider(
    "🚄 铁路技术效率 (Rail Tech)", 
    min_value=0.0, max_value=5.0, value=2.0, step=0.1,
    help="0.0=原始社会(寸步难行); 5.0=高铁时代(瞬息即达)。"
)

investment = st.sidebar.slider(
    "💰 基础设施初始投入 (CAPEX)", 
    min_value=20, max_value=300, value=150, step=10,
    help="重资产模式的启动资金。陆权需要高投入才能启动修路。"
)

steps = st.sidebar.slider("模拟步数 (Time)", 10, 150, 80)
# 动画速度实际上由刷新频率决定，这里简化为刷新频率
refresh_rate = st.sidebar.slider("渲染频率 (每N步画一次)", 1, 10, 2, help="数字越大，动画越流畅（跳过中间帧），推演越快。")
run_btn = st.sidebar.button("🚀 运行动态推演")

st.title("🌍 P003: 陆权论与基础设施护城河")

st.markdown("""
> **"谁统治了心脏地带，谁就统治了世界岛。" —— 麦金德 (1904)**

本模型将地缘政治中的**“陆权 (Land Power)”** 映射为商业中的**“重资产/基础设施战略”**。
* **红方 (Land Power)**: 代表 **京东/亚马逊**。起步慢，需要先亏损修路（建仓），但路网一旦建成，效率指数级上升。
* **蓝方 (Sea Power)**: 代表 **阿里/拼多多 (早期)**。起步快，利用现成边缘网络（社会化物流），但在核心深水区缺乏掌控力。
""")

st.info("👈 请调整左侧参数，点击“运行推演”开始铺设帝国铁路。")

# --- 历史锚点图片 (移至此处) ---
st.image(
    "https://assets.zyrosite.com/1evUiS818YahKfZE/railway-U6tS6npWHdII9JbQ.png",
    use_container_width=True,
    caption="历史原型：1900年代的西伯利亚大铁路。它是人类历史上第一次用钢铁克服了地理的阻隔。"
)

st.markdown("---") # 分割线，区分介绍区和运行区
if run_btn:
    model = LandPowerModel(width=30, height=30, rail_tech=rail_efficiency, logistics_investment=investment)
    
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.subheader("🌐 动态演化地图")
        map_placeholder = st.empty() 
        
    with col2:
        st.subheader("📈 实时资产与覆盖率")
        chart_placeholder = st.empty() 

    # 🔴【优化点】循环运行，但跳帧渲染
    for i in range(steps):
        model.step()
        
        # 性能优化：根据 refresh_rate 决定是否刷新 UI
        # 始终刷新最后一步，以确保看到最终结果
        if i % refresh_rate == 0 or i == steps - 1:
            fig = plot_logistics_map(model)
            map_placeholder.pyplot(fig)
            plt.close(fig) 
            
            data = model.datacollector.get_model_vars_dataframe()
            chart_placeholder.line_chart(data[['Land_Territory', 'Sea_Territory', 'Railways']])
            
            # 只有在画图的时候才休眠，否则全速跑计算
            time.sleep(0.05) 
    
    st.success("✅ 推演完成！")

    st.markdown("---")
    tab1, tab2 = st.tabs(["🏛️ 麦金德地缘视角", "💼 MBA 商业视角"])
    
    with tab1:
        st.markdown("### 🚂 历史原型：西伯利亚大铁路 (The Trans-Siberian Railway)")
        
        # 插入麦金德心脏地带示意图
        st.image(
            "https://www.whb.cn/u/cms/www/202208/031624444tk3.JPG", width=600,
            caption="麦金德的‘心脏地带’ (The Heartland) 理论示意图"
        )

        st.markdown("""
        > **"谁统治了东欧，谁就统治了心脏地带；谁统治了心脏地带，谁就统治了世界岛；谁统治了世界岛，谁就统治了世界。"** > —— 哈尔福德·麦金德 (Halford Mackinder), 1904年
        
        ---
        
        #### 1. 背景：哥伦布时代的终结
        在铁路出现之前的 400 年里（哥伦布时代），**海权是绝对的霸主**。
        * **原因**：水上运输的阻力远小于陆地。英国海军可以通过苏伊士运河，以极低的成本将兵力投送到世界任何角落。
        * **困境**：此时的沙俄（陆权），虽然坐拥巨大的腹地，但因为没有像样的道路，军队调动极慢，就像一个**"被困在冰原上的巨人"**。
        
        #### 2. 转折：西伯利亚大铁路 (1891-1916)
        技术的进步改变了地理的法则。沙俄修建了横贯 9000 公里的西伯利亚大铁路。
        * **物理意义**：这是人类历史上第一次，**陆地运输的速度和成本开始逼近海运**。
        * **模拟映射**：您在左侧调节的 **`Rail Tech` (铁路效率)**，如果拉到 2.0 以上，模拟的就是蒸汽机车的出现；如果拉到 5.0，模拟的就是现代高铁网络。
        
        #### 3. 麦金德的噩梦：内线作战 (Interior Lines)
        麦金德之所以在 1904 年发出警告，是因为他看到了海权的崩溃：
        * **海权的劣势**：英国舰队要绕着欧亚大陆边缘（Rimland）航行，路线长、补给难。
        * **陆权的优势**：铁路网建成后，心脏地带的国家可以利用**"内线优势"**，像扇面一样迅速向边缘辐射力量。
        * **代码体现**：在模拟器中，您会看到红方（陆权）一旦连通了铁路网，就可以在地图内部快速穿插，而蓝方（海权）只能在边缘慢吞吞地绕圈。这就是**"速度差"**带来的战略碾压。
        """)
        
        st.divider() # 分割线
        
        st.markdown("### ⚔️ 核心战略概念：内线作战 (Interior Lines)")
        
        col_text, col_img = st.columns([2, 1])
        
        with col_text:
            st.markdown("""
            **1. 几何学的胜利**
            想象一个披萨。
            * **内线 (陆权)**：站在披萨的圆心。去往任何边缘，只需走一条**半径**。
            * **外线 (海权)**：站在披萨的饼边。要去支援另一侧的友军，必须走半个**圆周**。
            * **数学真理**：两点之间直线最短。在铁路出现前，陆地摩擦力大，走半径比走圆周慢；**但铁路出现后 (Rail Efficiency > 2.0)，走半径的时间大大缩短，内线优势爆发。**
            
            **2. 拿破仑与德军的法宝**
            * **拿破仑**最擅长利用内线位置，在局部形成"多打少"，击溃分散的包围者。
            * **德国**在一战/二战中，利用发达的铁路网，在东线和西线之间快速调动兵力，这就是模拟器中红方 Agent 能快速穿插的原理。
            
            **3. 麦金德的噩梦**
            麦金德恐惧的不是铁路本身，而是铁路赋予了心脏地带国家**"在这个巨大的欧亚披萨上，随时向任何边缘投送力量"**的能力。
            """)
            
        with col_img:
            # 这是一个示意图，展示内线 vs 外线的几何差异
            st.image(
                "https://assets.zyrosite.com/1evUiS818YahKfZE/aco-a1-2ae-1-UPLksZynxxt3s8mC.png",
                caption="内线作战示意图：红方(中心)距离更短，蓝方(边缘)距离更长。",
                use_container_width=True
            )
    with tab2:
        st.markdown("### 💼 MBA 深度复盘：从“流量逻辑”到“基建逻辑”")
        
        st.info("""
        **核心洞察**：本模拟器揭示了商业世界中**“轻资产 (Sea Power)”**与**“重资产 (Land Power)”**的终极博弈。
        """)

        st.markdown("""
        #### 1. J 型曲线与“死亡之谷” (The J-Curve)
        * **模拟现象**：
            * 在前 20 步，红方 (Land Power) 的资源甚至可能是负增长。因为它把钱都拿去 `Build Railway` (修路) 了。
            * 与此同时，蓝方 (Sea Power) 早就占领了所有边缘市场，看起来赢麻了。
        * **商业映射**：
            * 这就是 **京东 (JD)** 或 **亚马逊 (Amazon)** 的早期困境。自建物流/AWS 数据中心需要巨额 **CAPEX (资本性支出)**。
            * **启示**：如果你选择陆权战略，你必须有足够的现金流熬过**“死亡之谷”**。但只要没死，拐点就会到来。

        #### 2. 边际成本的魔法 (Zero Marginal Cost)
        * **模拟现象**：
            * 到了第 50 步，红方在已铺设的铁路网上移动，消耗资源极低。
            * 而蓝方想要进入心脏地带（深水区/下沉市场），移动成本高达 10 倍。
        * **商业映射**：
            * **履约成本 (Fulfillment Cost)**：当京东的仓储网络覆盖全国时，它送一单快递的边际成本比通达系更低，且体验更好。
            * **壁垒**：这就是为什么拼多多早期只能做五环外（边缘/Rimland），因为攻入“五环内”需要极高的供应链效率支撑。

        #### 3. “中台”即内线 (Middle Platform as Interior Lines)
        * **模拟现象**：
            * 红方利用中心路网，可以瞬间将资源“调度”到地图任何角落，而蓝方必须绕路。
        * **商业映射**：
            * **数字化的西伯利亚铁路**：现代企业的 **“大中台战略”** (数据/技术中台) 本质上就是建立内线优势。
            * **APP 工厂 (字节跳动)**：为什么字节跳动能像流水线一样生产爆款 App？因为它的推荐算法、用户增长、变现系统是**通用的“铁路网”**。新业务只需关注产品逻辑，底层能力直接通过中台“运”过来。
            * **反面教材 (烟囱式架构)**：缺乏中台的企业，每个部门都在重复造轮子（各自修路）。这就像没有铁路的沙俄，各集团军（业务部）之间无法支援，被拥有内线优势的对手**各个击破**。

        #### 4. 终局思维：什么时候该转型？
        * **模拟结论**：
            * **红利期 (0-30步)**：跑马圈地，**海权最优** (轻资产，快)。
            * **存量期 (30步以后)**：拼效率、拼体验，**陆权称王** (重资产，稳)。
        * **CEO 警示**：
            * 许多独角兽死掉，是因为在行业进入深水区后，依然迷恋海权的轻快，**不愿意弄脏手去“修路”**。记住：**护城河是脏活累活堆出来的。**
        """)

else:
    st.info("👈 请调整左侧参数，点击“运行推演”开始铺设帝国铁路。")