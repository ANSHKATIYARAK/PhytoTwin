# Code 1: t-SNE Visualization (Binary & Multi)
import pandas as pd
import numpy as np
from sklearn.manifold import TSNE
from sklearn.preprocessing import StandardScaler
import matplotlib.pyplot as plt
import seaborn as sns
import os

# 1. 读取数据
input_file = 'processed_features.xlsx'
if not os.path.exists(input_file):
    print(f"错误: 找不到 {input_file}")
    exit()
df = pd.read_excel(input_file, engine='openpyxl')

# ==========================================
# A 组的 4, 6, 8为异常样本
# ==========================================
print(">>> 执行 Smart Clean (只剔除 Group A 的异常样本)...")
suspects = [4, 6, 8, 4.0, 6.0, 8.0]
# 保留条件：要么不是 A 组，要么不是嫌疑人
df_clean = df[~((df['Group'] == 'A') & (df['Plant_ID'].isin(suspects)))].copy()
print(f"清洗后样本数: {len(df_clean)}")

# 准备数据
feature_cols = [c for c in df_clean.columns if c not in ['Plant_ID', 'Group', 'Label_Binary', 'Label_Multi', 'Unnamed: 0']]
X = df_clean[feature_cols]
y_bin = df_clean['Label_Binary']
y_multi = df_clean['Label_Multi']

# t-SNE 计算 (采样以加快速度)
print(">>> 正在计算 t-SNE (这可能需要几分钟)...")
sample_size = min(5000, len(X))
indices = np.random.choice(len(X), sample_size, replace=False)

X_sample = X.iloc[indices]
y_bin_sample = y_bin.iloc[indices]
y_multi_sample = y_multi.iloc[indices]

scaler = StandardScaler()
X_scaled = scaler.fit_transform(X_sample)

tsne = TSNE(n_components=2, random_state=42, perplexity=30, init='pca', learning_rate='auto')
X_embedded = tsne.fit_transform(X_scaled)

# 保存原始数据
df_tsne_data = pd.DataFrame(X_embedded, columns=['Dimension 1', 'Dimension 2'])
df_tsne_data['Label_Binary'] = y_bin_sample.values
df_tsne_data['Label_Multi'] = y_multi_sample.values
df_tsne_data.to_excel("tSNE_Raw_Data.xlsx", index=False)
print(">>> t-SNE 原始数据已保存: tSNE_Raw_Data.xlsx")

# --- 绘图: 二分类 t-SNE ---
plt.figure(figsize=(10, 8))
sns.scatterplot(x=X_embedded[:, 0], y=X_embedded[:, 1], hue=y_bin_sample, palette=['green', 'red'], alpha=0.6)
plt.title('[Fig 1] t-SNE Visualization (Binary)', fontsize=14)
plt.legend(title='Class', labels=['Normal', 'Stress'])
plt.grid(True, linestyle='--', alpha=0.3)
plt.savefig("Fig1_tSNE_Binary.png", dpi=300)
plt.show()

# --- 绘图: 多分类 t-SNE ---
plt.figure(figsize=(10, 8))
# 定义 6 个类别的颜色
palette_multi = sns.color_palette("tab10", 6)
sns.scatterplot(x=X_embedded[:, 0], y=X_embedded[:, 1], hue=y_multi_sample, palette=palette_multi, alpha=0.6, legend='full')
plt.title('[Fig 2] t-SNE Visualization (Multi-class)', fontsize=14)
# 手动设置图例标签
class_names = ['Normal', 'Acid(pH3)', 'Acid(pH2)', 'Salt(300)', 'Salt(500)', 'Combined']
plt.legend(title='Stress Type', labels=class_names, loc='best')
plt.grid(True, linestyle='--', alpha=0.3)
plt.savefig("Fig2_tSNE_Multi.png", dpi=300)
plt.show()
print("Code 1 完成！")