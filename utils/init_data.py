# -*- coding: utf-8 -*-
"""
初始化葡萄酒数据集：合并红酒和白酒数据，生成SQL导入脚本
"""
import pandas as pd
import os

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data')

def init_wine_data():
    """合并红酒和白酒数据，生成wine.csv和wine.sql"""
    red = pd.read_csv(os.path.join(DATA_DIR, 'winequality-red.csv'), sep=';')
    white = pd.read_csv(os.path.join(DATA_DIR, 'winequality-white.csv'), sep=';')

    # CSV列名有空格，转换为下划线格式
    red.columns = [c.replace(' ', '_') for c in red.columns]
    white.columns = [c.replace(' ', '_') for c in white.columns]

    red['wine_type'] = 1   # 红葡萄酒
    white['wine_type'] = 0 # 白葡萄酒

    df = pd.concat([red, white], ignore_index=True)
    df.index = df.index + 1  # ID从1开始

    # 保存合并后的CSV
    df.to_csv(os.path.join(DATA_DIR, 'wine.csv'), index=True, index_label='id')

    # 生成SQL
    cols = ['wine_type', 'fixed_acidity', 'volatile_acidity', 'citric_acid',
            'residual_sugar', 'chlorides', 'free_sulfur_dioxide',
            'total_sulfur_dioxide', 'density', 'pH', 'sulphates',
            'alcohol', 'quality']

    lines = []
    lines.append("DROP TABLE IF EXISTS wine;")
    lines.append("""CREATE TABLE wine (
    id INT AUTO_INCREMENT PRIMARY KEY,
    wine_type INT COMMENT '0白葡萄酒 1红葡萄酒',
    fixed_acidity DECIMAL(5,2) COMMENT '固定酸度',
    volatile_acidity DECIMAL(5,3) COMMENT '挥发性酸度',
    citric_acid DECIMAL(5,3) COMMENT '柠檬酸',
    residual_sugar DECIMAL(6,2) COMMENT '残糖',
    chlorides DECIMAL(6,4) COMMENT '氯化物',
    free_sulfur_dioxide DECIMAL(7,2) COMMENT '游离二氧化硫',
    total_sulfur_dioxide DECIMAL(7,2) COMMENT '总二氧化硫',
    density DECIMAL(7,5) COMMENT '密度',
    pH DECIMAL(4,2) COMMENT 'pH值',
    sulphates DECIMAL(5,3) COMMENT '硫酸盐',
    alcohol DECIMAL(5,2) COMMENT '酒精度',
    quality INT COMMENT '质量评分(0-10)'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;""")

    # 插入数据
    values = []
    for idx, row in df.iterrows():
        v = [int(row['wine_type'])] + [round(row[c], 4) for c in cols[1:]]
        values.append("(" + ",".join(str(x) for x in v) + ")")

    batch_size = 500
    for i in range(0, len(values), batch_size):
        batch = values[i:i+batch_size]
        lines.append(f"INSERT INTO wine ({','.join(cols)}) VALUES {','.join(batch)};")

    # 质量分布统计表
    lines.append("DROP TABLE IF EXISTS qualitydis;")
    lines.append("CREATE TABLE qualitydis (quality INT PRIMARY KEY, count INT) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;")
    qd = df.groupby('quality').size().reset_index(name='count')
    qvals = [f"({int(r.quality)},{int(r['count'])})" for _, r in qd.iterrows()]
    lines.append(f"INSERT INTO qualitydis (quality, count) VALUES {','.join(qvals)};")

    # 预测记录表
    lines.append("""DROP TABLE IF EXISTS prediction;
CREATE TABLE prediction (
    id INT AUTO_INCREMENT PRIMARY KEY,
    wine_type INT,
    fixed_acidity DECIMAL(5,2),
    volatile_acidity DECIMAL(5,3),
    citric_acid DECIMAL(5,3),
    residual_sugar DECIMAL(6,2),
    chlorides DECIMAL(6,4),
    free_sulfur_dioxide DECIMAL(7,2),
    total_sulfur_dioxide DECIMAL(7,2),
    density DECIMAL(7,5),
    pH DECIMAL(4,2),
    sulphates DECIMAL(5,3),
    alcohol DECIMAL(5,2),
    predict_quality INT,
    real_quality INT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
""")

    with open(os.path.join(DATA_DIR, 'wine.sql'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines))

    print(f"[INIT] 数据集初始化完成！共 {len(df)} 条记录")
    print(f"       红葡萄酒: {len(red)} 条")
    print(f"       白葡萄酒: {len(white)} 条")
    return len(df)

if __name__ == '__main__':
    init_wine_data()
