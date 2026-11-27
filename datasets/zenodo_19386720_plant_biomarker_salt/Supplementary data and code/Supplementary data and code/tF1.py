import pandas as pd
import numpy as np
import lightgbm as lgb
from sklearn.model_selection import LeaveOneGroupOut
from sklearn.metrics import f1_score, accuracy_score
import matplotlib.pyplot as plt
import seaborn as sns
import os
import warnings

warnings.filterwarnings('ignore')

# ==========================================
# 1. 读取数据
# ==========================================
input_file = 'processed_features.xlsx'
if not os.path.exists(input_file):
    print(f"错误: 找不到 {input_file}")
    exit()

print(">>> [1/3] 正在读取数据...")
df_raw = pd.read_excel(input_file, engine='openpyxl')

print(">>> [2/3] 执行 Smart Clean (剔除 Group A 的 P4, P6, P8)...")
suspects = [4, 6, 8, 4.0, 6.0, 8.0]
# 执行剔除
df_clean = df_raw[~((df_raw['Group'] == 'A') & (df_raw['Plant_ID'].isin(suspects)))].copy()

# 打印清洗结果验证
print(f"  原始样本数: {len(df_raw)}")
print(f"  清洗后样本数: {len(df_clean)}")
print(f"  剔除样本数: {len(df_raw) - len(df_clean)}")

# 准备数据 
feature_cols = [c for c in df_clean.columns if c not in ['Plant_ID', 'Group', 'Label_Binary', 'Label_Multi', 'Unnamed: 0']]
X = df_clean[feature_cols]
groups = df_clean['Plant_ID'] # 这里的 Groups 已经不包含 A组的4,6,8了

# ==========================================
# 2. 定义计算每个受试者分数的函数
# ==========================================
def get_score_per_subject(X, y, groups, task_name, metric='f1'):
    print(f"  正在计算 {task_name} 的每株植物得分...")
    logo = LeaveOneGroupOut()
    
    subject_scores = []
    
    # 遍历每个 Group (即每个 Plant)
    for train_idx, test_idx in logo.split(X, y, groups):
        # 找出当前测试的是哪株植物
        test_plant_id = groups.iloc[test_idx].unique()[0]
        
        X_train, X_test = X.iloc[train_idx], X.iloc[test_idx]
        y_train, y_test = y.iloc[train_idx], y.iloc[test_idx]
        
        # 训练 LightGBM
        clf = lgb.LGBMClassifier(
            n_estimators=500, 
            learning_rate=0.05, 
            num_leaves=31, 
            random_state=42, 
            verbosity=-1,
            class_weight='balanced'
        )
        clf.fit(X_train, y_train)
        y_pred = clf.predict(X_test)
        
        # 计算指标
        if metric == 'f1':
            score = f1_score(y_test, y_pred, average='macro') # 多分类用 Macro
            if task_name == "二分类 (Binary)": # 二分类特殊处理
                 score = f1_score(y_test, y_pred, average='binary')
        else:
            score = accuracy_score(y_test, y_pred)
            
        subject_scores.append({'Plant_ID': f"Plant {test_plant_id}", 'Score': score})
        
    return pd.DataFrame(subject_scores)

# ==========================================
# 3. 执行计算
# ==========================================
print("\n>>> [3/3] 开始训练与评估...")

# A. 二分类 F1 (检测)
df_bin_f1 = get_score_per_subject(X, df_clean['Label_Binary'], groups, "二分类 (Binary)", metric='f1')

# B. 多分类 F1 (6种类别)
df_mul_f1 = get_score_per_subject(X, df_clean['Label_Multi'], groups, "多分类 (Multi-class)", metric='f1')

# C. 多分类 Accuracy 
df_mul_acc = get_score_per_subject(X, df_clean['Label_Multi'], groups, "多分类 (Multi-class)", metric='acc')

# ==========================================
# 4. 绘制直方图 (Bar Charts)
# ==========================================
def plot_bar_chart(df, title, color_code, filename):
    plt.figure(figsize=(12, 6))
    
    df = df.sort_values('Plant_ID')
    
    ax = sns.barplot(x='Plant_ID', y='Score', data=df, color=color_code, edgecolor='black', alpha=0.8)
    
    # 添加数值标签
    for i in ax.containers:
        ax.bar_label(i, fmt='%.3f', padding=3, fontsize=10)
        
    plt.title(title, fontsize=14, fontweight='bold')
    plt.ylim(0.0, 1.1) # Y轴范围
    plt.axhline(0.9, color='red', linestyle='--', linewidth=2, label='Target 90%') # 90% 达标线
    plt.legend(loc='lower right')
    plt.ylabel("Score")
    plt.xlabel("")
    plt.xticks(rotation=45)
    plt.grid(axis='y', linestyle='--', alpha=0.3)
    plt.tight_layout()
    plt.savefig(filename, dpi=300)
    plt.show()

# 颜色说明: 蓝色=二分类F1, 绿色=多分类F1, 紫色=多分类Accuracy
plot_bar_chart(df_bin_f1, "Histogram 1: F1 Score per Subject (Detection/Binary) - Clean Data", "skyblue", "Hist1_Binary_F1_Clean.png")
plot_bar_chart(df_mul_f1, "Histogram 2: F1 Score per Subject (Type & Level) - Clean Data", "lightgreen", "Hist2_Multi_F1_Clean.png")
plot_bar_chart(df_mul_acc, "Histogram 3: Accuracy per Subject (Type & Level) - Clean Data", "mediumpurple", "Hist3_Multi_Acc_Clean.png")

print("\n全部完成！三张柱状图已生成。")