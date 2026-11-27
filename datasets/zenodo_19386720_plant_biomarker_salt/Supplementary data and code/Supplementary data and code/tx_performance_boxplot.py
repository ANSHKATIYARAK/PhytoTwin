import pandas as pd
import numpy as np
import lightgbm as lgb
from sklearn.model_selection import LeaveOneGroupOut, StratifiedKFold
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score
import matplotlib.pyplot as plt
import seaborn as sns
import os
import warnings

warnings.filterwarnings('ignore')

# ==========================================
# 1. 准备数据 (Smart Clean)
# ==========================================
input_file = 'processed_features.xlsx'
if not os.path.exists(input_file):
    print(f"错误: 找不到 {input_file}")
    exit()

print(">>> [1/5] 读取数据并执行 Smart Clean...")
df = pd.read_excel(input_file, engine='openpyxl')

# 执行 Smart Clean (只剔除 A 组的 4, 6, 8)
suspects = [4, 6, 8, 4.0, 6.0, 8.0]
df_clean = df[~((df['Group'] == 'A') & (df['Plant_ID'].isin(suspects)))].copy()

# 准备特征
feature_cols = [c for c in df_clean.columns if c not in ['Plant_ID', 'Group', 'Label_Binary', 'Label_Multi', 'Unnamed: 0']]
X = df_clean[feature_cols]
y_bin = df_clean['Label_Binary']
y_multi = df_clean['Label_Multi']
groups = df_clean['Plant_ID']

# ==========================================
# 2. 定义核心评估函数
# ==========================================
def evaluate_model(X, y, groups, task='Binary', mode='Independent'):
    """
    计算四种指标: Accuracy, Precision, Recall, F1
    返回 DataFrame 用于画图
    """
    model = lgb.LGBMClassifier(n_estimators=500, learning_rate=0.05, verbosity=-1, random_state=42)
    results = []
    
    # 确定平均方法 (二分类用 binary, 多分类用 macro)
    avg_method = 'binary' if task == 'Binary' else 'macro'
    
    # 选择交叉验证方式
    if mode == 'Independent':
        cv = LeaveOneGroupOut()
        splitter = cv.split(X, y, groups)
        desc = "LOGO (Subject-Independent)"
    else:
        cv = StratifiedKFold(n_splits=10, shuffle=True, random_state=42)
        splitter = cv.split(X, y)
        desc = "10-Fold (Subject-Dependent)"
        
    print(f"  正在运行: {task} - {desc} ...")
    
    for train_idx, test_idx in splitter:
        model.fit(X.iloc[train_idx], y.iloc[train_idx])
        pred = model.predict(X.iloc[test_idx])
        
        # 计算四个指标
        acc = accuracy_score(y.iloc[test_idx], pred)
        prec = precision_score(y.iloc[test_idx], pred, average=avg_method, zero_division=0)
        rec = recall_score(y.iloc[test_idx], pred, average=avg_method, zero_division=0)
        f1 = f1_score(y.iloc[test_idx], pred, average=avg_method, zero_division=0)
        
        results.append({'Metric': 'Accuracy', 'Score': acc})
        results.append({'Metric': 'Precision', 'Score': prec})
        results.append({'Metric': 'Recall', 'Score': rec})
        results.append({'Metric': 'F1 Score', 'Score': f1})
        
    return pd.DataFrame(results)

# ==========================================
# 3. 绘图函数
# ==========================================
def plot_boxplot(df, title, filename):
    plt.figure(figsize=(9, 6))
    
    # 画箱线图
    sns.boxplot(data=df, x='Metric', y='Score', width=0.5, palette="Set2")
    # 画散点图 (Swarmplot)
    sns.swarmplot(data=df, x='Metric', y='Score', color=".25", size=4)
    
    plt.title(title, fontsize=14, fontweight='bold')
    plt.ylabel('Score', fontsize=12)
    plt.xlabel('')
    plt.ylim(0.8, 1.02) # 聚焦高分区域
    plt.grid(axis='y', linestyle='--', alpha=0.5)
    plt.tight_layout()
    plt.savefig(filename, dpi=300)
    plt.show()

# ==========================================
# 4. 执行生成四张图
# ==========================================

# --- 1. 二分类 (Binary) ---
print("\n>>> [2/5] 生成 Figure 8a (Binary - Dependent)...")
df_bin_dep = evaluate_model(X, y_bin, groups, task='Binary', mode='Dependent')
plot_boxplot(df_bin_dep, 'Figure 8a: Binary Classification (Subject-Dependent)', 'Figure8a_Binary_Dependent.png')

print("\n>>> [3/5] 生成 Figure 8b (Binary - Independent)...")
df_bin_ind = evaluate_model(X, y_bin, groups, task='Binary', mode='Independent')
plot_boxplot(df_bin_ind, 'Figure 8b: Binary Classification (Subject-Independent)', 'Figure8a_Binary_Independent.png')

# --- 2. 多分类 (Multi-class) ---
print("\n>>> [4/5] 生成 Figure 9a (Multi - Dependent)...")
df_mul_dep = evaluate_model(X, y_multi, groups, task='Multi', mode='Dependent')
plot_boxplot(df_mul_dep, 'Figure 9a: Multi-class Classification (Subject-Dependent)', 'Figure9a_Multi_Dependent.png')

print("\n>>> [5/5] 生成 Figure 9b (Multi - Independent)...")
df_mul_ind = evaluate_model(X, y_multi, groups, task='Multi', mode='Independent')
plot_boxplot(df_mul_ind, 'Figure 9b: Multi-class Classification (Subject-Independent)', 'Figure9b_Multi_Independent.png')

# 保存所有数据到 Excel 方便查阅
with pd.ExcelWriter('Performance_Metrics_Detailed.xlsx') as writer:
    df_bin_dep.to_excel(writer, sheet_name='Binary_Dependent', index=False)
    df_bin_ind.to_excel(writer, sheet_name='Binary_Independent', index=False)
    df_mul_dep.to_excel(writer, sheet_name='Multi_Dependent', index=False)
    df_mul_ind.to_excel(writer, sheet_name='Multi_Independent', index=False)

print("\n全部完成！四张详细的箱线图已生成。")