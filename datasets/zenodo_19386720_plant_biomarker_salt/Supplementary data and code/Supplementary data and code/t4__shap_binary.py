# Code 4 : SHAP Analysis 
import pandas as pd
import numpy as np
import lightgbm as lgb
import shap
import matplotlib.pyplot as plt
import os
import warnings

warnings.filterwarnings('ignore')

# 1. 读取与清洗 (Smart Clean)
input_file = 'processed_features.xlsx'
if not os.path.exists(input_file):
    print(f"错误: 找不到 {input_file}")
    exit()

df = pd.read_excel(input_file, engine='openpyxl')
suspects = [4, 6, 8, 4.0, 6.0, 8.0]
df_clean = df[~((df['Group'] == 'A') & (df['Plant_ID'].isin(suspects)))].copy()

# 准备特征
feature_cols = [c for c in df_clean.columns if c not in ['Plant_ID', 'Group', 'Label_Binary', 'Label_Multi', 'Unnamed: 0']]
X = df_clean[feature_cols]
y_multi = df_clean['Label_Multi']
y_bin = df_clean['Label_Binary']

print(f"特征矩阵形状: {X.shape}") # 确认特征数量 (应该 > 6)

# 2. 训练模型
print(">>> 训练模型用于 SHAP 分析...")
model_multi = lgb.LGBMClassifier(n_estimators=500, learning_rate=0.05, verbosity=-1, random_state=42)
model_multi.fit(X, y_multi)

model_bin = lgb.LGBMClassifier(n_estimators=500, learning_rate=0.05, verbosity=-1, random_state=42)
model_bin.fit(X, y_bin)

# 3. 计算 SHAP
print(">>> 计算 SHAP 值 (采样 2000 个点)...")
X_sample = X.sample(n=min(2000, len(X)), random_state=42)
explainer_multi = shap.TreeExplainer(model_multi)
shap_values_multi = explainer_multi.shap_values(X_sample)

explainer_bin = shap.TreeExplainer(model_bin)
shap_values_bin = explainer_bin.shap_values(X_sample)

def get_shap_for_class(shap_obj, class_idx, class_count):
    if isinstance(shap_obj, list):
        return shap_obj[class_idx]
    
    elif isinstance(shap_obj, np.ndarray):
        if len(shap_obj.shape) == 3 and shap_obj.shape[2] == class_count:
            return shap_obj[:, :, class_idx]
        elif len(shap_obj.shape) == 3 and shap_obj.shape[0] == class_count:
            return shap_obj[class_idx]
            
    return shap_obj # 无法识别，原样返回

class_names = ['Normal', 'Acid(pH3)', 'Acid(pH2)', 'Salt(300)', 'Salt(500)', 'Combined']
sensor_types = ['pH', 'K', 'H2O2']

# --- SHAP 桑基图数据 ---
print(">>> 生成 Fig 10 (Sankey 数据)...")
sankey_data = []

for i, cls in enumerate(class_names):
    shap_matrix = get_shap_for_class(shap_values_multi, i, len(class_names))
    
    # 验证提取是否正确
    if shap_matrix.shape[1] != X.shape[1]:
        print(f"警告: 类别 {cls} 的 SHAP 维度 {shap_matrix.shape} 与 特征维度 {X.shape} 不匹配!")
        continue
        
    vals = np.abs(shap_matrix).mean(axis=0) # 这里的 vals 长度应等于特征数
    
    for sensor in sensor_types:
        sensor_cols = [c for c in X.columns if sensor in c]
        sensor_indices = [X.columns.get_loc(c) for c in sensor_cols]
        total_importance = np.sum(vals[sensor_indices])
        sankey_data.append({'Class': cls, 'Sensor': sensor, 'Importance': total_importance})

pd.DataFrame(sankey_data).to_excel("Fig10_SHAP_Sankey_Data.xlsx", index=False)
print("Sankey 数据已保存。")

# --- 每一类的 Summary Dot Plot ---
print(">>> 生成 Fig 11-16 (各类别 Dot Plots)...")
for i, cls in enumerate(class_names):
    shap_matrix = get_shap_for_class(shap_values_multi, i, len(class_names))
    
    plt.figure()
    shap.summary_plot(shap_matrix, X_sample, show=False, plot_size=(8, 6))
    plt.title(f'[Fig {11+i}] SHAP Impact for {cls}', fontsize=14)
    plt.tight_layout()
    plt.savefig(f"Fig{11+i}_SHAP_{cls}.png", dpi=300)
    plt.close()

# --- 二分类 Stacked Plot ---
print(">>> 生成 Fig 17 (二分类 Stacked)...")
# 二分类同样应用智能逻辑
if isinstance(shap_values_bin, list):
    shap_bin_target = shap_values_bin[1] # 取 Positive 类
elif isinstance(shap_values_bin, np.ndarray) and len(shap_values_bin.shape) == 2:
    shap_bin_target = shap_values_bin # 已经是 (N, F)
else:
    # 尝试提取
    shap_bin_target = get_shap_for_class(shap_values_bin, 1, 2)

plt.figure(figsize=(10, 6))
shap.summary_plot(shap_bin_target, X_sample, plot_type="bar", show=False)
plt.title('[Fig 17] SHAP Feature Importance (Binary)', fontsize=14)
plt.tight_layout()
plt.savefig("Fig17_SHAP_Binary_Stack.png", dpi=300)
plt.show()
# 保存数据
pd.DataFrame(np.abs(shap_bin_target).mean(axis=0), index=X.columns, columns=['Importance']).to_excel("Fig17_Data.xlsx")

# --- 多分类 Stacked Plot ---
print(">>> 生成 Fig 18 (多分类 Stacked)...")
plt.figure(figsize=(10, 6))

# 聚合所有类别的 SHAP
all_shap_matrices = [get_shap_for_class(shap_values_multi, i, len(class_names)) for i in range(len(class_names))]
shap_sum = np.sum([np.abs(m).mean(axis=0) for m in all_shap_matrices], axis=0)

indices = np.argsort(shap_sum)[-20:] # Top 20 features
plt.barh(range(len(indices)), shap_sum[indices], color='teal')
plt.yticks(range(len(indices)), X.columns[indices])
plt.xlabel('Total mean |SHAP value|')
plt.title('[Fig 18] Global Feature Importance (Multi-class)', fontsize=14)
plt.tight_layout()
plt.savefig("Fig18_SHAP_Multi_Global.png", dpi=300)
plt.show()
pd.DataFrame(shap_sum, index=X.columns, columns=['Total_Importance']).to_excel("Fig18_Data.xlsx")

print("Code 4 完成！")