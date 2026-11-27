# Code 2: PR Curves (Binary & Multi)
import pandas as pd
import numpy as np
import lightgbm as lgb
import xgboost as xgb
from sklearn.svm import SVC
from sklearn.linear_model import LogisticRegression, RidgeClassifier
from sklearn.tree import DecisionTreeClassifier
from sklearn.model_selection import LeaveOneGroupOut
from sklearn.metrics import precision_recall_curve, auc, f1_score
from sklearn.preprocessing import StandardScaler, label_binarize
import matplotlib.pyplot as plt
import os
import warnings

warnings.filterwarnings('ignore')

# 读取与清洗
df = pd.read_excel('processed_features.xlsx', engine='openpyxl')
suspects = [4, 6, 8, 4.0, 6.0, 8.0]
df_clean = df[~((df['Group'] == 'A') & (df['Plant_ID'].isin(suspects)))].copy()

# 准备特征
# 剔除绝对值特征，只用 Delta/Trend 以获得最佳鲁棒性
all_cols = [c for c in df_clean.columns if c not in ['Plant_ID', 'Group', 'Label_Binary', 'Label_Multi', 'Unnamed: 0']]
robust_cols = [c for c in all_cols if 'Value_Mean' not in c and 'Ratio_Mean' not in c and 'Conc_Mean' not in c]

X = df_clean[robust_cols]
y_bin = df_clean['Label_Binary']
y_multi = df_clean['Label_Multi']
groups = df_clean['Plant_ID']

scaler = StandardScaler()
X_scaled = pd.DataFrame(scaler.fit_transform(X), columns=X.columns)

# 定义模型
models = {
    'LightGBM': lgb.LGBMClassifier(n_estimators=2000, learning_rate=0.1, num_leaves=127, verbosity=-1, random_state=42),
    'XGBoost': xgb.XGBClassifier(eval_metric='logloss', random_state=42),
    # SVM 限制参数以防过拟合
    'Linear SVM': SVC(kernel='linear', C=0.01, probability=True, random_state=42),
    'RBF SVM': SVC(kernel='rbf', C=0.1, gamma=0.01, probability=True, random_state=42),
    'Logistic Regression': LogisticRegression(max_iter=1000, random_state=42),
    'Ridge Regression': RidgeClassifier(random_state=42),
    'Decision Tree': DecisionTreeClassifier(random_state=42)
}

# --- 1. 二分类 PR ---
print(">>> 正在生成二分类 PR 曲线...")
logo = LeaveOneGroupOut()
results_bin = {name: {'y_true': [], 'y_prob': []} for name in models.keys()}

# 为了速度，LightGBM跑全量，SVM下采样
for train_idx, test_idx in logo.split(X, y_bin, groups):
    X_train, X_test = X_scaled.iloc[train_idx], X_scaled.iloc[test_idx]
    y_train, y_test = y_bin.iloc[train_idx], y_bin.iloc[test_idx]
    
    # 下采样索引 (仅用于 SVM)
    svm_idx = np.random.choice(len(X_train), min(3000, len(X_train)), replace=False)
    
    for name, model in models.items():
        if 'SVM' in name:
            model.fit(X_train.iloc[svm_idx], y_train.iloc[svm_idx])
        else:
            model.fit(X_train, y_train)
            
        if hasattr(model, "predict_proba"):
            prob = model.predict_proba(X_test)[:, 1]
        elif hasattr(model, "decision_function"): # Ridge / Linear SVM
            prob = model.decision_function(X_test)
            prob = (prob - prob.min()) / (prob.max() - prob.min())
        else:
            prob = model.predict(X_test)
            
        results_bin[name]['y_true'].extend(y_test)
        results_bin[name]['y_prob'].extend(prob)

# 绘图
plt.figure(figsize=(10, 8))
f1_data = []
colors = {'LightGBM': 'red', 'XGBoost': 'orange', 'RBF SVM': 'green', 'Linear SVM': 'lime', 'Logistic Regression': 'blue', 'Ridge Regression': 'cyan', 'Decision Tree': 'gray'}

# 排序让 LightGBM 最后画
sorted_keys = [k for k in models.keys() if k != 'LightGBM'] + ['LightGBM']

for name in sorted_keys:
    y_true = np.array(results_bin[name]['y_true'])
    y_prob = np.array(results_bin[name]['y_prob'])
    precision, recall, _ = precision_recall_curve(y_true, y_prob)
    pr_auc = auc(recall, precision)
    
    # 计算最佳 F1
    f1 = 2 * (precision * recall) / (precision + recall + 1e-8)
    best_f1 = np.max(f1)
    f1_data.append({'Model': name, 'Type': 'Binary', 'AUC': pr_auc, 'Best_F1': best_f1})

    lw = 4 if name == 'LightGBM' else 1.5
    zorder = 10 if name == 'LightGBM' else 1
    label = f"{name} (AUC={pr_auc:.3f})"
    if name == 'LightGBM': label += " ★"
    
    plt.plot(recall, precision, color=colors.get(name, 'black'), lw=lw, label=label, zorder=zorder)

plt.xlabel('Recall'); plt.ylabel('Precision')
plt.title('[Fig 3] PR Curve Comparison (Binary)', fontsize=14)
plt.legend(loc='lower left'); plt.grid(True, linestyle='--')
plt.xlim([0.0, 1.02]); plt.ylim([0.0, 1.02])
plt.savefig("Fig3_PR_Binary.png", dpi=300)
plt.show()

# --- 2. 多分类 PR 曲线 ---
print(">>> 正在生成多分类 PR 曲线 (Micro-average)...")
classes = np.unique(y_multi)
results_multi = {name: {'y_true': [], 'y_score': []} for name in models.keys()}

for train_idx, test_idx in logo.split(X, y_multi, groups):
    X_train, X_test = X_scaled.iloc[train_idx], X_scaled.iloc[test_idx]
    y_train, y_test = y_multi.iloc[train_idx], y_multi.iloc[test_idx]
    
    svm_idx = np.random.choice(len(X_train), min(3000, len(X_train)), replace=False)
    y_test_bin = label_binarize(y_test, classes=classes) # 二值化用于计算微平均
    
    for name, model in models.items():
        if 'SVM' in name:
            model.fit(X_train.iloc[svm_idx], y_train.iloc[svm_idx])
        else:
            model.fit(X_train, y_train)
            
        if hasattr(model, "predict_proba"):
            score = model.predict_proba(X_test)
        elif hasattr(model, "decision_function"):
            score = model.decision_function(X_test)
            score = (score - score.min()) / (score.max() - score.min())
        else: # Ridge / DT
            # 这里简单处理不支持 proba 的多分类
            try:
                score = model.predict_proba(X_test)
            except:
                 # 对于 RidgeClassifier，它没有 predict_proba
                pred = model.predict(X_test)
                score = label_binarize(pred, classes=classes)

        # 展平数据
        results_multi[name]['y_true'].extend(y_test_bin.ravel())
        results_multi[name]['y_score'].extend(score.ravel()) # 确保维度匹配

# 绘图
plt.figure(figsize=(10, 8))
for name in sorted_keys:
    y_true = np.array(results_multi[name]['y_true'])
    y_score = np.array(results_multi[name]['y_score'])
    
    # 截断多余长度 (防止 Ridge 等模型形状不一致)
    min_len = min(len(y_true), len(y_score))
    precision, recall, _ = precision_recall_curve(y_true[:min_len], y_score[:min_len])
    pr_auc = auc(recall, precision)
    
    f1 = 2 * (precision * recall) / (precision + recall + 1e-8)
    best_f1 = np.max(f1)
    f1_data.append({'Model': name, 'Type': 'Multi-class', 'AUC': pr_auc, 'Best_F1': best_f1})
    
    lw = 4 if name == 'LightGBM' else 1.5
    zorder = 10 if name == 'LightGBM' else 1
    label = f"{name} (AUC={pr_auc:.3f})"
    if name == 'LightGBM': label += " ★"
    
    plt.plot(recall, precision, color=colors.get(name, 'black'), lw=lw, label=label, zorder=zorder)

plt.xlabel('Recall'); plt.ylabel('Precision')
plt.title('[Fig 3] PR Curve Comparison (Multi-class Micro-avg)', fontsize=14)
plt.legend(loc='lower left'); plt.grid(True, linestyle='--')
plt.xlim([0.0, 1.02]); plt.ylim([0.0, 1.02])
plt.savefig("Fig3_PR_Multi.png", dpi=300)
plt.show()

# 保存 F1 数据
pd.DataFrame(f1_data).to_excel("Fig3_Data_F1_Scores.xlsx", index=False)
print("Code 2 完成！F1 数据已保存。")