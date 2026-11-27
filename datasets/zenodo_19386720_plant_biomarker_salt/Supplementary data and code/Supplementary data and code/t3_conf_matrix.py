# Code 3: Confusion Matrices (Binary & Multi)
import pandas as pd
import numpy as np
import lightgbm as lgb
from sklearn.model_selection import LeaveOneGroupOut
from sklearn.metrics import confusion_matrix, ConfusionMatrixDisplay
import matplotlib.pyplot as plt
import os
import warnings

warnings.filterwarnings('ignore')

# 读取与 Smart Clean
df = pd.read_excel('processed_features.xlsx', engine='openpyxl')
suspects = [4, 6, 8, 4.0, 6.0, 8.0]
df_clean = df[~((df['Group'] == 'A') & (df['Plant_ID'].isin(suspects)))].copy()

feature_cols = [c for c in df_clean.columns if c not in ['Plant_ID', 'Group', 'Label_Binary', 'Label_Multi', 'Unnamed: 0']]
robust_cols = [c for c in feature_cols if 'Value_Mean' not in c] # 鲁棒特征
X = df_clean[robust_cols]
y_bin = df_clean['Label_Binary']
y_multi = df_clean['Label_Multi']
groups = df_clean['Plant_ID']

logo = LeaveOneGroupOut()
clf = lgb.LGBMClassifier(n_estimators=2000, learning_rate=0.1, num_leaves=127, verbosity=-1, random_state=42)

# --- 1. 二分类混淆矩 ---
print(">>> 生成二分类混淆矩阵...")
y_true_bin = []
y_pred_bin = []

for train_idx, test_idx in logo.split(X, y_bin, groups):
    clf.fit(X.iloc[train_idx], y_bin.iloc[train_idx])
    y_pred_bin.extend(clf.predict(X.iloc[test_idx]))
    y_true_bin.extend(y_bin.iloc[test_idx])

cm_bin = confusion_matrix(y_true_bin, y_pred_bin, normalize='true')
# 保存数据
pd.DataFrame(cm_bin, index=['Normal', 'Stress'], columns=['Pred_Normal', 'Pred_Stress']).to_excel("Fig4_CM_Binary_Data.xlsx")

plt.figure(figsize=(8, 6))
disp = ConfusionMatrixDisplay(confusion_matrix=cm_bin, display_labels=['Normal', 'Stress'])
disp.plot(cmap='Blues', values_format='.2%', ax=plt.gca())
plt.title('[Fig 4] Confusion Matrix (Binary)', fontsize=14)
plt.tight_layout()
plt.savefig("Fig4_CM_Binary.png", dpi=300)
plt.show()

# --- 2. 多分类混淆矩阵 ---
print(">>> 生成多分类混淆矩阵...")
y_true_multi = []
y_pred_multi = []

for train_idx, test_idx in logo.split(X, y_multi, groups):
    clf.fit(X.iloc[train_idx], y_multi.iloc[train_idx])
    y_pred_multi.extend(clf.predict(X.iloc[test_idx]))
    y_true_multi.extend(y_multi.iloc[test_idx])

class_names = ['Normal', 'Acid(pH3)', 'Acid(pH2)', 'Salt(300)', 'Salt(500)', 'Combined']
cm_multi = confusion_matrix(y_true_multi, y_pred_multi, normalize='true')
# 保存数据
pd.DataFrame(cm_multi, index=class_names, columns=[f'Pred_{c}' for c in class_names]).to_excel("Fig5_CM_Multi_Data.xlsx")

plt.figure(figsize=(10, 8))
disp = ConfusionMatrixDisplay(confusion_matrix=cm_multi, display_labels=class_names)
disp.plot(cmap='Blues', values_format='.2%', ax=plt.gca(), xticks_rotation=45)
plt.title('[Fig 5] Confusion Matrix (Multi-class)', fontsize=14)
plt.tight_layout()
plt.savefig("Fig5_CM_Multi.png", dpi=300)
plt.show()
print("Code 3 完成！")