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

# 2. 训练模型
print(">>> 正在重训模型 (LightGBM Multi-class)...")
model = lgb.LGBMClassifier(n_estimators=500, learning_rate=0.05, verbosity=-1, random_state=42)
model.fit(X, y_multi)

# 3. 计算 SHAP
print(">>> 计算 SHAP 值...")
X_sample = X.sample(n=min(2000, len(X)), random_state=42)
explainer = shap.TreeExplainer(model)
shap_values = explainer.shap_values(X_sample)

# 4. 智能提取与堆叠数据构建
print(">>> 构建六色堆叠图数据...")
class_names = ['Normal', 'Acid(pH3)', 'Acid(pH2)', 'Salt(300)', 'Salt(500)', 'Combined']
feature_names = X.columns

# 创建一个 DataFrame: 行=特征, 列=类别, 值=平均|SHAP|
importance_df = pd.DataFrame(index=feature_names, columns=class_names)

def get_shap_matrix(shap_obj, idx, count):
    if isinstance(shap_obj, list): return shap_obj[idx]
    if isinstance(shap_obj, np.ndarray):
        if len(shap_obj.shape) == 3 and shap_obj.shape[2] == count: return shap_obj[:, :, idx]
        elif len(shap_obj.shape) == 3 and shap_obj.shape[0] == count: return shap_obj[idx]
    return shap_obj

for i, cls in enumerate(class_names):
    # 提取该类别的矩阵
    matrix = get_shap_matrix(shap_values, i, len(class_names))
    # 计算该类别下，每个特征的平均绝对贡献
    mean_abs_shap = np.abs(matrix).mean(axis=0)
    importance_df[cls] = mean_abs_shap

# 5. 排序与绘图
# 按“总贡献”排序，取前 20 个最重要的特征
importance_df['Total'] = importance_df.sum(axis=1)
top_20_df = importance_df.sort_values('Total', ascending=True).tail(20)
# 删掉 Total 列以便绘图
plot_df = top_20_df.drop(columns=['Total'])

# 绘制堆叠条形图
print(">>> 正在绘图 [Figure 18]...")
ax = plot_df.plot(kind='barh', stacked=True, figsize=(10, 8), colormap='tab10', width=0.8)

plt.title('Figure 18: SHAP Feature Importance Stacked Plot (Multi-class)', fontsize=14)
plt.xlabel('mean(|SHAP value|) (average impact on model output probability)')
plt.ylabel('Features')
plt.legend(title='Stress Type', bbox_to_anchor=(1.05, 1), loc='upper left')
plt.grid(axis='x', linestyle='--', alpha=0.3)
plt.tight_layout()

# 保存
plt.savefig("Figure18_SHAP_Multi_Stacked_Correct.png", dpi=300)
plt.show()

# 保存数据表格
top_20_df.to_excel("Figure18_Stacked_Data.xlsx")
print(">>> 完成！图表已保存为 'Figure18_SHAP_Multi_Stacked_Correct.png'，数据已保存。")