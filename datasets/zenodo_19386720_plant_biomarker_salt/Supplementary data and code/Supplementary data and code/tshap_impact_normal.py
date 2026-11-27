import pandas as pd
import numpy as np
import lightgbm as lgb
import shap
import matplotlib.pyplot as plt
import os
import warnings

warnings.filterwarnings('ignore')

input_file = 'processed_features.xlsx'
if not os.path.exists(input_file):
    print(f"错误: 找不到 {input_file}")
    exit()

print(">>> [1/4] 读取数据并执行 Smart Clean...")
df = pd.read_excel(input_file, engine='openpyxl')

suspects = [4, 6, 8, 4.0, 6.0, 8.0]
df_clean = df[~((df['Group'] == 'A') & (df['Plant_ID'].isin(suspects)))].copy()

# 准备特征和标签
feature_cols = [c for c in df_clean.columns if c not in ['Plant_ID', 'Group', 'Label_Binary', 'Label_Multi', 'Unnamed: 0']]
X = df_clean[feature_cols]
y_multi = df_clean['Label_Multi']

# 定义六个分类的名称 
class_names = [
    'Normal', 
    'Acid stress (pH=3)', 
    'Acid stress (pH=2)', 
    'Salt stress (300 mM)', 
    'Salt stress (500 mM)', 
    'Combined stress'
]

# ==========================================
# 2. 训练模型与计算 SHAP
# ==========================================
print(">>> [2/4] 训练 LightGBM 多分类模型...")
model = lgb.LGBMClassifier(n_estimators=500, learning_rate=0.05, verbosity=-1, random_state=42)
model.fit(X, y_multi)

print(">>> [3/4] 计算 SHAP 值 (采样 2000 个点)...")
# 采样加速计算
X_sample = X.sample(n=min(2000, len(X)), random_state=42)
explainer = shap.TreeExplainer(model)
shap_values = explainer.shap_values(X_sample)

# --- 辅助函数：智能提取 SHAP 矩阵 ---
def get_shap_for_class(shap_obj, idx, count):
    # 兼容 list 和 array 两种返回格式
    if isinstance(shap_obj, list): return shap_obj[idx]
    if isinstance(shap_obj, np.ndarray):
        if len(shap_obj.shape) == 3 and shap_obj.shape[2] == count: return shap_obj[:, :, idx]
        elif len(shap_obj.shape) == 3 and shap_obj.shape[0] == count: return shap_obj[idx]
    return shap_obj

# ==========================================
# 3. 生成 (Sankey 数据 & 堆叠图)
# ==========================================
print("\n>>> [4/4] 正在生成 Figure 10 (传感器贡献分析)...")

# 定义三大传感器
sensors = ['pH', 'K', 'H2O2']
sankey_rows = []
sensor_contributions = {cls: {s: 0.0 for s in sensors} for cls in class_names}

for i, cls_name in enumerate(class_names):
    # 1. 获取该类别的 SHAP 矩阵
    shap_matrix = get_shap_for_class(shap_values, i, len(class_names))
    # 2. 计算每个特征的平均绝对影响力 (|SHAP| mean)
    feature_importance = np.abs(shap_matrix).mean(axis=0)
    
    # 3. 按传感器归类求和
    for feat_idx, feat_name in enumerate(X.columns):
        val = feature_importance[feat_idx]
        
        # 判断特征属于哪个传感器
        found_sensor = None
        if 'pH' in feat_name: found_sensor = 'pH'
        elif 'K_' in feat_name or 'K' in feat_name: found_sensor = 'K' # 包含 K_Ratio 等
        elif 'H2O2' in feat_name: found_sensor = 'H2O2'
        
        if found_sensor:
            sensor_contributions[cls_name][found_sensor] += val

# --- A. 导出 Sankey 数据表 (Source -> Target -> Value) ---
for cls_name in class_names:
    for sensor in sensors:
        val = sensor_contributions[cls_name][sensor]
        sankey_rows.append({
            'Source (Sensor)': f"{sensor} Sensor",
            'Target (Class)': cls_name,
            'Value (Importance)': val
        })

df_sankey = pd.DataFrame(sankey_rows)
df_sankey.to_excel("Figure10_Sankey_Data.xlsx", index=False)
print("  >>> Sankey 数据已保存: Figure10_Sankey_Data.xlsx (可直接用于 Origin)")

# --- B. 绘制堆叠柱状图 ---
# 将字典转为 DataFrame 用于绘图
df_plot = pd.DataFrame(sensor_contributions).T # 行=Class, 列=Sensor
# 归一化 (显示百分比贡献)
df_plot_pct = df_plot.div(df_plot.sum(axis=1), axis=0) * 100

ax = df_plot_pct.plot(kind='bar', stacked=True, figsize=(10, 6), color=['#1f77b4', '#ff7f0e', '#2ca02c'])
plt.title('Figure 10: Sensor Contribution per Stress Class', fontsize=14)
plt.ylabel('Contribution (%)')
plt.xlabel('Stress Class')
plt.legend(title='Sensor Type', bbox_to_anchor=(1.05, 1), loc='upper left')
plt.xticks(rotation=45, ha='right')
plt.grid(axis='y', linestyle='--', alpha=0.3)
plt.tight_layout()
plt.savefig("Figure10_Sensor_Contribution.png", dpi=300)
plt.show()

# ==========================================
# 4. 生成 (各分类独立 SHAP 图)
# ==========================================
print("\n>>> 正在生成 Figure 11-16 (各分类详细分析)...")

for i, cls_name in enumerate(class_names):
    # 清理文件名中的特殊字符
    safe_name = cls_name.replace(" ", "_").replace("(", "").replace(")", "").replace("=", "_")
    print(f"  绘制: {cls_name} ...")
    
    shap_matrix = get_shap_for_class(shap_values, i, len(class_names))
    
    plt.figure()
    # 绘制 Summary Plot (Dot plot)
    shap.summary_plot(shap_matrix, X_sample, show=False, plot_size=(8, 6))
    plt.title(f'Figure {11+i}: SHAP Impact for {cls_name}', fontsize=14)
    plt.tight_layout()
    plt.savefig(f"Figure{11+i}_SHAP_{safe_name}.png", dpi=300)
    plt.close()

print("\n全部完成！")
print("1. Figure 10 数据在 'Figure10_Sankey_Data.xlsx'。")
print("2. Figure 10 图片在 'Figure10_Sensor_Contribution.png'。")
print("3. Figure 11-16 图片已生成。")