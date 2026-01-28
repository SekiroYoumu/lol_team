#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
观鸟记录分析器
功能：解析观鸟记录，按分类学排序，查询保护等级，生成Excel和PDF报告
"""

import pandas as pd
import re
from datetime import datetime
import requests
import time
from pathlib import Path
import json
from bird_taxonomy_database import (
    BIRD_ORDER_SEQUENCE, 
    BIRD_FAMILY_INFO, 
    get_bird_protection_level, 
    get_bird_taxonomy
)

class BirdAnalyzer:
    def __init__(self, input_file):
        self.input_file = input_file
        self.birds_data = []
        
        # 使用新的分类学目顺序
        self.taxonomy_order = {order: idx for idx, order in enumerate(BIRD_ORDER_SEQUENCE)}
        
        # 现在使用数据库中的函数获取保护等级
    
    def parse_bird_file(self):
        """解析观鸟记录文件"""
        print("正在解析观鸟记录文件...")
        
        with open(self.input_file, 'r', encoding='utf-8') as f:
            lines = f.readlines()
        
        for line in lines:
            line = line.strip()
            if line.startswith('鸟种'):
                parts = line.split('\t')
                if len(parts) >= 5:
                    bird_info = {
                        'sequence': int(parts[1]),
                        'chinese_name': parts[2],
                        'english_name': parts[3],
                        'scientific_name': parts[4],
                        'observation_time': parts[5] if len(parts) > 5 else '',
                        'location': parts[6] if len(parts) > 6 else '',
                        'description': parts[7] if len(parts) > 7 else '',
                        'count': int(parts[8]) if len(parts) > 8 and parts[8].isdigit() else 1
                    }
                    self.birds_data.append(bird_info)
        
        print(f"成功解析 {len(self.birds_data)} 种鸟类记录")
        return self.birds_data
    
    def get_taxonomy_info(self, scientific_name):
        """根据学名获取分类学信息"""
        # 从birds_data中找到对应的中文名
        chinese_name = None
        for bird in self.birds_data:
            if bird['scientific_name'] == scientific_name:
                chinese_name = bird['chinese_name']
                break
        
        if chinese_name:
            taxonomy = get_bird_taxonomy(chinese_name)
            return taxonomy["order"], taxonomy["family"], taxonomy["order"], taxonomy["family"]
        else:
            # 如果找不到中文名，返回未知
            return "未知目", "未知科", "未知目", "未知科"
    
    def get_protection_level(self, chinese_name):
        """获取保护等级"""
        return get_bird_protection_level(chinese_name)
    
    def sort_by_taxonomy(self):
        """按分类学顺序排序"""
        print("正在按分类学顺序排序...")
        
        for bird in self.birds_data:
            order_en, family_en, order_cn, family_cn = self.get_taxonomy_info(bird['scientific_name'])
            bird['order_en'] = order_en
            bird['family_en'] = family_en
            bird['order_cn'] = order_cn
            bird['family_cn'] = family_cn
            bird['protection_level'] = self.get_protection_level(bird['chinese_name'])
            bird['taxonomy_sort_key'] = self.taxonomy_order.get(order_en, 999)
        
        # 按目、科、学名排序
        self.birds_data.sort(key=lambda x: (x['taxonomy_sort_key'], x['family_en'], x['scientific_name']))
        
        print("分类学排序完成")
        return self.birds_data

def main():
    input_file = r"d:\python\birds\aboutbirds_lifelist_20251010_214952.txt"
    
    analyzer = BirdAnalyzer(input_file)
    
    # 解析文件
    birds = analyzer.parse_bird_file()
    
    # 按分类学排序
    sorted_birds = analyzer.sort_by_taxonomy()
    
    # 创建DataFrame
    df = pd.DataFrame(sorted_birds)
    
    # 重新排列列的顺序
    columns_order = [
        'sequence', 'order_cn', 'family_cn', 'chinese_name', 'english_name', 
        'scientific_name', 'protection_level', 'observation_time', 'location'
    ]
    
    df_output = df[columns_order].copy()
    df_output.columns = [
        '原序号', '目', '科', '中文名', '英文名', 
        '学名', '保护等级', '观察时间', '观察地点'
    ]
    
    # 保存为Excel
    excel_file = r"d:\python\birds\观鸟记录_分类学排序.xlsx"
    df_output.to_excel(excel_file, index=False, engine='openpyxl')
    print(f"Excel文件已保存: {excel_file}")
    
    # 显示统计信息
    print(f"\n=== 统计信息 ===")
    print(f"总物种数: {len(df_output)}")
    print(f"目的数量: {df_output['目'].nunique()}")
    print(f"科的数量: {df_output['科'].nunique()}")
    
    print(f"\n=== 保护等级统计 ===")
    protection_stats = df_output['保护等级'].value_counts()
    for level, count in protection_stats.items():
        print(f"{level}: {count}种")
    
    print(f"\n=== 各目物种数量 ===")
    order_stats = df_output['目'].value_counts()
    for order, count in order_stats.items():
        print(f"{order}: {count}种")

if __name__ == "__main__":
    main()