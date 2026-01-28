#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PDF报告生成器
功能：生成美观的观鸟记录PDF报告
"""

from reportlab.lib.pagesizes import A4, letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch, cm
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
from reportlab.platypus.tableofcontents import TableOfContents
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import pandas as pd
from datetime import datetime
import os

class BirdReportPDF:
    def __init__(self, data_file, output_file):
        self.data_file = data_file
        self.output_file = output_file
        self.doc = SimpleDocTemplate(output_file, pagesize=A4,
                                   rightMargin=72, leftMargin=72,
                                   topMargin=72, bottomMargin=18)
        self.story = []
        self.styles = getSampleStyleSheet()
        
        # 尝试注册中文字体
        try:
            # Windows系统字体路径
            font_paths = [
                'C:/Windows/Fonts/simsun.ttc',  # 宋体
                'C:/Windows/Fonts/simhei.ttf',  # 黑体
                'C:/Windows/Fonts/msyh.ttc',    # 微软雅黑
            ]
            
            for font_path in font_paths:
                if os.path.exists(font_path):
                    pdfmetrics.registerFont(TTFont('Chinese', font_path))
                    break
            else:
                print("警告：未找到中文字体，将使用默认字体")
        except Exception as e:
            print(f"字体注册失败: {e}")
        
        # 创建自定义样式
        self.create_styles()
    
    def create_styles(self):
        """创建自定义样式"""
        # 标题样式
        self.title_style = ParagraphStyle(
            'CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=24,
            spaceAfter=30,
            alignment=1,  # 居中
            textColor=colors.darkblue
        )
        
        # 副标题样式
        self.subtitle_style = ParagraphStyle(
            'CustomSubtitle',
            parent=self.styles['Heading2'],
            fontSize=16,
            spaceAfter=20,
            textColor=colors.darkgreen
        )
        
        # 正文样式
        self.body_style = ParagraphStyle(
            'CustomBody',
            parent=self.styles['Normal'],
            fontSize=12,
            spaceAfter=12
        )
        
        # 统计信息样式
        self.stats_style = ParagraphStyle(
            'StatsStyle',
            parent=self.styles['Normal'],
            fontSize=11,
            leftIndent=20,
            spaceAfter=6
        )
    
    def add_title_page(self):
        """添加标题页"""
        # 主标题
        title = Paragraph("2025年观鸟记录报告", self.title_style)
        self.story.append(title)
        self.story.append(Spacer(1, 0.5*inch))
        
        # 副标题
        subtitle = Paragraph("基于分类学排序的鸟类保护等级分析", self.subtitle_style)
        self.story.append(subtitle)
        self.story.append(Spacer(1, 1*inch))
        
        # 报告信息
        report_info = f"""
        <b>报告生成时间：</b>{datetime.now().strftime('%Y年%m月%d日 %H:%M:%S')}<br/>
        <b>数据来源：</b>懂鸟·成就清单导出<br/>
        <b>记录版本：</b>IOC14.1<br/>
        <b>分类标准：</b>国际鸟类学会（IOC）世界鸟类名录<br/>
        <b>保护等级标准：</b>《国家重点保护野生动物名录》(2021年版)<br/>
        <b>三有动物标准：</b>《有重要生态、科学、社会价值的陆生野生动物名录》(2023年版)
        """
        
        info_para = Paragraph(report_info, self.body_style)
        self.story.append(info_para)
        self.story.append(PageBreak())
    
    def add_summary_statistics(self, df):
        """添加统计摘要"""
        # 统计摘要标题
        summary_title = Paragraph("统计摘要", self.subtitle_style)
        self.story.append(summary_title)
        
        # 基本统计
        total_species = len(df)
        total_orders = df['目'].nunique()
        total_families = df['科'].nunique()
        
        basic_stats = f"""
        <b>总物种数：</b>{total_species} 种<br/>
        <b>涉及目数：</b>{total_orders} 个目<br/>
        <b>涉及科数：</b>{total_families} 个科<br/>
        """
        
        basic_para = Paragraph(basic_stats, self.body_style)
        self.story.append(basic_para)
        self.story.append(Spacer(1, 0.2*inch))
        
        # 保护等级统计
        protection_title = Paragraph("保护等级分布", self.subtitle_style)
        self.story.append(protection_title)
        
        protection_stats = df['保护等级'].value_counts()
        protection_data = [['保护等级', '物种数量', '占比']]
        
        for level, count in protection_stats.items():
            percentage = f"{count/total_species*100:.1f}%"
            protection_data.append([level, str(count), percentage])
        
        protection_table = Table(protection_data, colWidths=[3*inch, 1.5*inch, 1*inch])
        protection_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        
        self.story.append(protection_table)
        self.story.append(Spacer(1, 0.3*inch))
        
        # 各目物种数量统计
        order_title = Paragraph("各目物种数量分布", self.subtitle_style)
        self.story.append(order_title)
        
        order_stats = df['目'].value_counts().head(10)  # 显示前10个目
        order_data = [['目', '物种数量', '占比']]
        
        for order, count in order_stats.items():
            percentage = f"{count/total_species*100:.1f}%"
            order_data.append([order, str(count), percentage])
        
        order_table = Table(order_data, colWidths=[3*inch, 1.5*inch, 1*inch])
        order_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.darkblue),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.lightblue),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        
        self.story.append(order_table)
        self.story.append(PageBreak())
    
    def add_species_list(self, df):
        """添加物种清单"""
        # 物种清单标题
        list_title = Paragraph("物种清单（按分类学排序）", self.subtitle_style)
        self.story.append(list_title)
        self.story.append(Spacer(1, 0.2*inch))
        
        # 准备表格数据
        table_data = [['序号', '目', '科', '中文名', '英文名', '学名', '保护等级']]
        
        for idx, row in df.iterrows():
            table_data.append([
                str(idx + 1),
                row['目'],
                row['科'],
                row['中文名'],
                row['英文名'][:20] + '...' if len(row['英文名']) > 20 else row['英文名'],  # 限制英文名长度
                row['学名'],
                row['保护等级']
            ])
        
        # 创建表格
        col_widths = [0.5*inch, 1*inch, 1*inch, 1.2*inch, 1.5*inch, 1.5*inch, 1.3*inch]
        species_table = Table(table_data, colWidths=col_widths, repeatRows=1)
        
        # 设置表格样式
        table_style = [
            ('BACKGROUND', (0, 0), (-1, 0), colors.darkgreen),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('FONTSIZE', (0, 1), (-1, -1), 8),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ]
        
        # 为不同保护等级设置不同的背景色
        for i, row in enumerate(table_data[1:], 1):
            if '国家一级' in row[6]:
                table_style.append(('BACKGROUND', (0, i), (-1, i), colors.lightcoral))
            elif '国家二级' in row[6]:
                table_style.append(('BACKGROUND', (0, i), (-1, i), colors.lightyellow))
            elif '三有' in row[6]:
                table_style.append(('BACKGROUND', (0, i), (-1, i), colors.lightgreen))
            else:
                table_style.append(('BACKGROUND', (0, i), (-1, i), colors.lightgrey))
        
        species_table.setStyle(TableStyle(table_style))
        self.story.append(species_table)
    
    def add_protection_analysis(self, df):
        """添加保护等级分析"""
        self.story.append(PageBreak())
        
        analysis_title = Paragraph("保护等级分析", self.subtitle_style)
        self.story.append(analysis_title)
        
        # 分析文本
        analysis_text = """
        <b>保护等级说明：</b><br/>
        • <b>国家一级保护动物：</b>濒危程度最高，受到最严格保护<br/>
        • <b>国家二级保护动物：</b>珍贵稀有或濒危程度较高的物种<br/>
        • <b>三有保护动物：</b>有重要生态、科学、社会价值的陆生野生动物<br/>
        • <b>一般保护动物：</b>其他需要保护的野生动物<br/><br/>
        
        <b>观察建议：</b><br/>
        1. 遇到国家重点保护动物时，应保持适当距离，避免干扰其正常活动<br/>
        2. 禁止捕猎、伤害任何野生鸟类<br/>
        3. 发现受伤的保护动物应及时联系当地野生动物保护部门<br/>
        4. 观鸟时遵循"只观察、不干扰"的原则<br/>
        5. 积极参与鸟类保护宣传和教育活动
        """
        
        analysis_para = Paragraph(analysis_text, self.body_style)
        self.story.append(analysis_para)
    
    def generate_pdf(self):
        """生成PDF报告"""
        try:
            # 读取Excel数据
            df = pd.read_excel(self.data_file)
            
            # 添加各个部分
            self.add_title_page()
            self.add_summary_statistics(df)
            self.add_species_list(df)
            self.add_protection_analysis(df)
            
            # 生成PDF
            self.doc.build(self.story)
            print(f"PDF报告已生成: {self.output_file}")
            
        except Exception as e:
            print(f"生成PDF时出错: {e}")
            return False
        
        return True

def main():
    """主函数"""
    excel_file = r"d:\python\birds\观鸟记录_分类学排序.xlsx"
    pdf_file = r"d:\python\birds\观鸟记录报告.pdf"
    
    # 生成PDF报告
    pdf_generator = BirdReportPDF(excel_file, pdf_file)
    success = pdf_generator.generate_pdf()
    
    if success:
        print("PDF报告生成成功！")
    else:
        print("PDF报告生成失败！")

if __name__ == "__main__":
    main()