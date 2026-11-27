# Code 5: Ablation & Time Analysis
import pandas as pd
import numpy as np
import lightgbm as lgb
from sklearn.model_selection import LeaveOneGroupOut
from sklearn.metrics import accuracy_score, f1_score
import matplotlib.pyplot as plt
import os
import warnings

warnings.filterwarnings('ignore')

# 读取与 Smart Clean
df = pd.read_excel('processed_features.xlsx', engine='openpyxl')
suspects = [4, 6, 8, 4.0, 6.0, 8.0]
df_clean = df[~((df['Group'] == 'A') & (df['Plant_ID'].isin(suspects)))].copy()

y_target = df_clean['Label_Binary']
groups = df_clean['Plant_ID']
all_feats = [c for c in df_clean.columns if c not in ['Plant_ID', 'Group', 'Label_Binary', 'Label_Multi', 'Unnamed: 0']]

strong_clf = lgb.LGBMClassifier(n_estimators=2000, learning_rate=0.1, num_leaves=127, verbosity=-1, random_state=42)
logo = LeaveOneGroupOut()

# --- 1. 消融实验数据表格 ---
print(">>> 正在生成消融实验数据...")
sensor_combinations = {
    'pH Only': ['pH'], 'K+ Only': ['K_'], 'H2O2 Only': ['H2O2'],
    'pH + K+': ['pH', 'K_'], 'pH + H2O2': ['pH', 'H2O2'], 'K+ + H2O2': ['K_', 'H2O2'],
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
        f1s.append(f1_score(y_target.iloc[test_idx], pred, average='binary'))
        accs.append(accuracy_score(y_target.iloc[test_idx], pred))
    
    results_ablation.append({'Combination': name, 'Accuracy': np.mean(accs), 'F1 Score': np.mean(f1s)})
    print(f"  {name}: F1={np.mean(f1s):.4f}")

pd.DataFrame(results_ablation).to_excel("Ablation_Study_Data.xlsx", index=False)

# --- 2. 时间分析 ---
print(">>> 正在生成时间分析 (含 0.5h)...")
# 0.5, 2, 4, 6, 8 小时
time_points = [0.5, 2, 4, 6, 8]
points_per_hour = 360 
results_time = []

for hours in time_points:
    n_samples = int(hours * points_per_hour)
    df_cut = df_clean.groupby(['Plant_ID', 'Group']).head(n_samples)
    X_cut = df_cut[all_feats]
    y_cut = df_cut['Label_Binary']
    groups_cut = df_cut['Plant_ID']
    
    f1s, accs = [], []
    for train_idx, test_idx in logo.split(X_cut, y_cut, groups_cut):
        strong_clf.fit(X_cut.iloc[train_idx], y_cut.iloc[train_idx])
        pred = strong_clf.predict(X_cut.iloc[test_idx])
        f1s.append(f1_score(y_cut.iloc[test_idx], pred, average='binary'))
        accs.append(accuracy_score(y_cut.iloc[test_idx], pred))
        
    results_time.append({'Duration': hours, 'Accuracy': np.mean(accs), 'F1 Score': np.mean(f1s)})
    print(f"  Duration {hours}h: F1={np.mean(f1s):.4f}")

df_time = pd.DataFrame(results_time)
df_time.to_excel("Time_Analysis_Data.xlsx", index=False)

# 绘图
plt.figure(figsize=(9, 6))
plt.plot(df_time['Duration'], df_time['Accuracy'], marker='o', label='Accuracy', linewidth=2)
plt.plot(df_time['Duration'], df_time['F1 Score'], marker='s', linestyle='--', label='F1 Score', linewidth=2)
plt.title('[Fig 19] Impact of Time Duration (Smart Clean)', fontsize=14)
plt.xlabel('Time Duration (hours)'); plt.ylabel('Score')
plt.ylim(0.85, 1.02); plt.xticks(time_points); plt.grid(True, linestyle='--', alpha=0.5)
plt.legend()

for i, txt in enumerate(df_time['Accuracy']):
    plt.annotate(f"{txt:.3f}", (df_time['Duration'][i], df_time['Accuracy'][i]), 
                 xytext=(0, 10), textcoords='offset points', ha='center', color='blue')

plt.tight_layout()
plt.savefig("Fig19_Time_Analysis.png", dpi=300)
plt.show()
print("Code 5 完成！所有任务搞定。")