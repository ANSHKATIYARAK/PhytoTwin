import pandas as pd
import numpy as np
import lightgbm as lgb
import shap
import os
import warnings
from pyecharts import options as opts
from pyecharts.charts import Sankey

warnings.filterwarnings('ignore')

# 1. 读取与清洗 (Smart Clean)
input_file = 'processed_features.xlsx'
if not os.path.exists(input_file):
    print(f"错误: 找不到 {input_file}")
    exit()

df = pd.read_excel(input_file, engine='openpyxl')
suspects = [4, 6, 8, 4.0, 6.0, 8.0]
df_clean = df[~((df['Group'] == 'A') & (df['Plant_ID'].isin(suspects)))].copy()

feature_cols = [c for c in df_clean.columns if c not in ['Plant_ID', 'Group', 'Label_Binary', 'Label_Multi', 'Unnamed: 0']]
X = df_clean[feature_cols]
y_multi = df_clean['Label_Multi']
class_names = ['Normal', 'Acid (pH=3)', 'Acid (pH=2)', 'Salt (300mM)', 'Salt (500mM)', 'Combined']

# 2. 训练与 SHAP
model = lgb.LGBMClassifier(n_estimators=500, learning_rate=0.05, verbosity=-1, random_state=42)
model.fit(X, y_multi)
X_sample = X.sample(n=min(2000, len(X)), random_state=42)
explainer = shap.TreeExplainer(model)
shap_values = explainer.shap_values(X_sample)

def get_shap_for_class(shap_obj, idx, count):
    if isinstance(shap_obj, list): return shap_obj[idx]
    if isinstance(shap_obj, np.ndarray):
        if len(shap_obj.shape) == 3 and shap_obj.shape[2] == count: return shap_obj[:, :, idx]
        elif len(shap_obj.shape) == 3 and shap_obj.shape[0] == count: return shap_obj[idx]
    return shap_obj

# 3. 整合数据
sensors = ['pH Sensor', 'K Sensor', 'H2O2 Sensor']
links = []
nodes = []
for s in sensors: nodes.append({"name": s})
for c in class_names: nodes.append({"name": c})

for i, cls_name in enumerate(class_names):
    shap_matrix = get_shap_for_class(shap_values, i, len(class_names))
    vals = np.abs(shap_matrix).mean(axis=0)
    sensor_totals = {'pH Sensor': 0.0, 'K Sensor': 0.0, 'H2O2 Sensor': 0.0}
    for feat_idx, feat_name in enumerate(X.columns):
        if 'pH' in feat_name: sensor_totals['pH Sensor'] += vals[feat_idx]
        elif 'K_' in feat_name or 'K' in feat_name: sensor_totals['K Sensor'] += vals[feat_idx]
        elif 'H2O2' in feat_name: sensor_totals['H2O2 Sensor'] += vals[feat_idx]
    for sensor_name, total_val in sensor_totals.items():
        if total_val > 0.001:
            links.append({"source": sensor_name, "target": cls_name, "value": round(total_val, 4)})

# ==========================================
# 4. 生成 HTML 桑基图 
# ==========================================
print(">>> 生成 HTML 网页文件 (宽屏版)...")

c = (
    Sankey(init_opts=opts.InitOpts(width="1600px", height="900px", theme="white"))
    .add(
        "SHAP Contributions",
        nodes,
        links,
        linestyle_opt=opts.LineStyleOpts(opacity=0.3, curve=0.6, color="source"), # 曲线更圆润一点
        label_opts=opts.LabelOpts(position="right", font_size=13, font_weight="bold"),
        node_gap=40, # 节点上下间距拉大，不挤
        pos_top="15%",    # 顶部狠狠留出 15% 的空地，标题绝对碰不到图
        pos_bottom="10%", 
        pos_left="15%",   # 左侧留白 15%，整体图表向右移
        pos_right="20%"   # 右侧留白 20%，给右边的文字留足空间
    )
    .set_global_opts(
        title_opts=opts.TitleOpts(
            title="Figure 10: Sensor Contribution Analysis",
            subtitle="SHAP Sankey Diagram (Impact Flow)",
            pos_left="center",
            pos_top="20px",    # 标题固定在最上面
            title_textstyle_opts=opts.TextStyleOpts(font_size=20)
        ),
        # 工具栏放到右上角最边缘
        toolbox_opts=opts.ToolboxOpts(is_show=True, pos_right="50px", pos_top="20px"),
        tooltip_opts=opts.TooltipOpts(trigger="item", trigger_on="mousemove|click")
    )
)

output_file = "Figure10_Sankey_Wide.html"
c.render(output_file)

print(f"\n生成完毕！请打开文件: {output_file}")