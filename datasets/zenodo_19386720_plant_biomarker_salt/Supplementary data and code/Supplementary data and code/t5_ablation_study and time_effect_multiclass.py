import pandas as pd
import numpy as np
import lightgbm as lgb
from sklearn.model_selection import LeaveOneGroupOut
from sklearn.metrics import accuracy_score, f1_score
import matplotlib.pyplot as plt
import warnings

warnings.filterwarnings('ignore')

# 1. 读取与 Smart Clean
df = pd.read_excel('processed_features.xlsx', engine='openpyxl')
suspects = [4, 6, 8, 4.0, 6.0, 8.0]
df_clean = df[~((df['Group'] == 'A') & (df['Plant_ID'].isin(suspects)))].copy()

# 【修改点1】目标标签改为多分类标签 Label_Multi
y_target = df_clean['Label_Multi']
groups = df_clean['Plant_ID']
all_feats = [c for c in df_clean.columns if c not in ['Plant_ID', 'Group', 'Label_Binary', 'Label_Multi', 'Unnamed: 0']]
logo = LeaveOneGroupOut()
# LightGBM 会自动根据 y_target 的类别数量识别为多分类任务 (multiclass)
strong_clf = lgb.LGBMClassifier(
    n_estimators=500,  # 树的数量减少到 500，提速 4 倍
    num_leaves=31,  # 降低复杂度，防止死记硬背数据点
    learning_rate=0.05,  # 稍微调低学习率配合树的减少
    verbosity=-1,
    random_state=42,
    n_jobs=-1  # 【核心】调用所有 CPU 核心狂奔！
)

# --- 1. 多分类：消融实验数据表格 ---
print(">>> 正在生成多分类消融实验数据 (Macro F1)...")
sensor_combinations = {
    'pH Only': ['pH'],
    'K+ Only': ['K_'],
    'H2O2 Only': ['H2O2'],
    'pH + K+': ['pH', 'K_'],
    'pH + H2O2': ['pH', 'H2O2'],
    'K+ + H2O2': ['K_', 'H2O2'],
    'All Sensors': ['pH', 'K_', 'H2O2']
}
results_ablation = []

for name, keywords in sensor_combinations.items():
    feats = [c for c in all_feats if any(k in c for k in keywords)]
    if not feats: continue
    X_sub = df_clean[feats]

    f1s = []
    accs = []
    for train_idx, test_idx in logo.split(X_sub, y_target, groups):
        strong_clf.fit(X_sub.iloc[train_idx], y_target.iloc[train_idx])
        pred = strong_clf.predict(X_sub.iloc[test_idx])

        # 【修改点2】多分类计算宏平均 (Macro F1)
        f1s.append(f1_score(y_target.iloc[test_idx], pred, average='macro'))
        accs.append(accuracy_score(y_target.iloc[test_idx], pred))

    results_ablation.append({'Combination': name, 'Accuracy': np.mean(accs), 'Macro_F1_Score': np.mean(f1s)})
    print(f"  {name}: Macro F1={np.mean(f1s):.4f}, Accuracy={np.mean(accs):.4f}")

# 保存多分类消融实验结果
pd.DataFrame(results_ablation).to_excel("Ablation_Study_Multi_Data.xlsx", index=False)
print("  => 多分类消融实验数据已保存至 Ablation_Study_Multi_Data.xlsx\n")

# --- 2. 多分类：时间分析 ---
print(">>> 正在生成多分类时间分析 (含 0.5h)...")
time_points = [0.5, 2, 4, 6, 8]
points_per_hour = 360  # 假设每10秒一个点，一小时360个点
results_time = []

for hours in time_points:
    n_samples = int(hours * points_per_hour)
    df_cut = df_clean.groupby(['Plant_ID', 'Group']).head(n_samples)
    X_cut = df_cut[all_feats]
    y_cut = df_cut['Label_Multi']  # 【同步修改为多分类】
    groups_cut = df_cut['Plant_ID']

    f1s, accs = [], []
    for train_idx, test_idx in logo.split(X_cut, y_cut, groups_cut):
        strong_clf.fit(X_cut.iloc[train_idx], y_cut.iloc[train_idx])
        pred = strong_clf.predict(X_cut.iloc[test_idx])

        # 【修改点3】时间分析也采用 Macro F1
        f1s.append(f1_score(y_cut.iloc[test_idx], pred, average='macro'))
        accs.append(accuracy_score(y_cut.iloc[test_idx], pred))

    results_time.append({'Duration': hours, 'Accuracy': np.mean(accs), 'Macro_F1_Score': np.mean(f1s)})
    print(f"  Duration {hours}h: Macro F1={np.mean(f1s):.4f}, Accuracy={np.mean(accs):.4f}")

df_time = pd.DataFrame(results_time)
df_time.to_excel("Time_Analysis_Multi_Data.xlsx", index=False)

# 绘图：多分类时间对模型性能的影响
plt.figure(figsize=(9, 6))
plt.plot(df_time['Duration'], df_time['Accuracy'], marker='o', label='Accuracy', linewidth=2)
plt.plot(df_time['Duration'], df_time['Macro_F1_Score'], marker='s', linestyle='--', label='Macro F1 Score',
         linewidth=2)
plt.title('[Fig 19] Impact of Time Duration (Multi-Class)', fontsize=14)
plt.xlabel('Time Duration (hours)')
plt.ylabel('Score')
plt.ylim(0.70, 1.02)  # 多分类分数通常会比二分类低一点，这里扩大了Y轴下限范围以便展示
plt.xticks(time_points)
plt.grid(True, linestyle='--', alpha=0.5)
plt.legend()

for i, txt in enumerate(df_time['Accuracy']):
    plt.annotate(f"{txt:.3f}", (df_time['Duration'][i], df_time['Accuracy'][i]),
                 xytext=(0, 10), textcoords='offset points', ha='center', color='blue')

plt.tight_layout()
plt.savefig("Fig19_Time_Analysis_Multi.png", dpi=300)
plt.show()

print("多分类消融与时间分析完成！所有文件已保存。")