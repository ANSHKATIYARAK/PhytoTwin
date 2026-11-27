import pandas as pd
import numpy as np
import os

def make_features(input_file):
    if not os.path.exists(input_file):
        print(f"错误: 找不到文件 '{input_file}'")
        print("请确认文件名是否正确，或者文件是否和脚本在同一个目录下。")
        return None

    print(f"正在读取文件: {input_file} ...")
    
    try:
        df = pd.read_excel(input_file, engine='openpyxl')
    except Exception as e:
        print(f"读取 Excel 失败，请检查是否安装了 openpyxl 库。错误信息: {e}")
        return None

    # 定义特征提取函数
    def extract_rolling_features(df, window_size=10):
        feature_list = []
        # 按植物(Plant_ID)和实验组(Group)分组，因为每组是一段连续的时间序列
        grouped = df.groupby(['Plant_ID', 'Group'])
        
        print("正在进行特征提取 (滑动窗口 + 基准线校准)...")
        
        for (plant, group), group_df in grouped:
            group_df = group_df.sort_values('Time (s)')
            
            # --- 基准线校准 (Baseline Correction) ---
            # 这一步消除了“植物个体差异”。
            # 我们不看绝对pH值，只看“相对于实验开始时，pH下降了多少”
            base_K = group_df['K_Ratio'].iloc[:5].mean()
            base_pH = group_df['pH_Value'].iloc[:5].mean()
            base_H2O2 = group_df['H2O2_Conc'].iloc[:5].mean()
            
            # 生成 Delta 特征
            group_df = group_df.copy()
            group_df['K_Delta'] = group_df['K_Ratio'] - base_K
            group_df['pH_Delta'] = group_df['pH_Value'] - base_pH
            group_df['H2O2_Delta'] = group_df['H2O2_Conc'] - base_H2O2
            
            # --- 滑动窗口统计 (Rolling Stats) ---
            # 捕捉数据的波动性 (Std) 和 趋势 (Slope)
            cols = ['K_Ratio', 'pH_Value', 'H2O2_Conc', 'K_Delta', 'pH_Delta', 'H2O2_Delta']
            roller = group_df[cols].rolling(window=window_size, min_periods=window_size)
            
            # 提取均值、标准差、最大值、最小值
            feats = roller.agg(['mean', 'std', 'max', 'min'])
            # 扁平化列名 (例如 ('pH_Value', 'mean') -> 'pH_Value_mean')
            feats.columns = [f'{c}_{stat}' for c, stat in feats.columns]
            
            # 提取趋势 (Trend/Slope): 当前值 - 窗口前的值
            trend = group_df[cols].diff(window_size)
            trend.columns = [f'{c}_Trend' for c in cols]
            
            # 合并所有特征
            # 重置索引以确保对齐
            group_df = group_df.reset_index(drop=True)
            feats = feats.reset_index(drop=True)
            trend = trend.reset_index(drop=True)
            
            final = pd.concat([group_df[['Plant_ID', 'Group']], feats, trend], axis=1)
            final = final.dropna() # 去除前面滑动窗口产生的空值
            feature_list.append(final)
            
        return pd.concat(feature_list, ignore_index=True)

    # 3. 执行提取
    df_features = extract_rolling_features(df)
    
    # 4. 标签编码
    # 二分类标签: A(正常)=0, 其他(胁迫)=1
    df_features['Label_Binary'] = df_features['Group'].apply(lambda x: 0 if x == 'A' else 1)
    
    # 多分类标签: A=0, B=1, ... F=5
    group_map = {'A':0, 'B':1, 'C':2, 'D':3, 'E':4, 'F':5}
    df_features['Label_Multi'] = df_features['Group'].map(group_map)
    
    print(f"特征提取完成！最终维度: {df_features.shape}")
    
    # 可选：保存一下特征工程后的数据，方便检查
    # df_features.to_excel("processed_features.xlsx", index=False)
    
    return df_features

if __name__ == "__main__":
    df_final = make_features('plant_data.xlsx')
    
    if df_final is not None:
        print(df_final.head())
        
        # 把处理好的特征保存成一个新的 Excel 文件，供后面使用
        output_file = 'processed_features.xlsx'
        df_final.to_excel(output_file, index=False)
        print(f"成功！数据已保存到: {output_file}，请运行 Step 2。")