import xlsxwriter


def create_process_flow_tea_excel():
    workbook = xlsxwriter.Workbook("Process_Flow_TEA_Model_V6.xlsx")
    worksheet = workbook.add_worksheet("TEA_Model")

    # ==========================================
    # 颜色与样式定义 (Color Coding Definitions)
    # ==========================================
    # 表头与分区标题
    header_fmt = workbook.add_format(
        {
            "bold": True,
            "bg_color": "#203764",
            "font_color": "white",
            "border": 1,
            "align": "center",
        }
    )
    sub_header_fmt = workbook.add_format(
        {"bold": True, "bg_color": "#D9E1F2", "font_color": "#203764", "border": 1}
    )
    calc_header_fmt = workbook.add_format(
        {"bold": True, "bg_color": "#E4DFEC", "font_color": "#203764", "border": 1}
    )

    # 🔵 蓝色: 权威文献提取 (NE 2024 / BatPaC)
    lit_fmt = workbook.add_format(
        {"bg_color": "#DEEBF7", "border": 1, "num_format": "#,##0.00"}
    )
    lit_pct_fmt = workbook.add_format(
        {"bg_color": "#DEEBF7", "border": 1, "num_format": "0.00%"}
    )
    lit_money_fmt = workbook.add_format(
        {"bg_color": "#DEEBF7", "border": 1, "num_format": "$#,##0"}
    )

    # 🟢 绿色: 用户工艺与设备假设 (SHO / LZCO 物理参数)
    usr_fmt = workbook.add_format(
        {"bg_color": "#E2EFDA", "border": 1, "num_format": "#,##0.00"}
    )
    usr_money_fmt = workbook.add_format(
        {"bg_color": "#E2EFDA", "border": 1, "num_format": "$#,##0"}
    )

    # 🟡 黄色: 市场与宏观波动变量 (电价 / 工资 / BOM)
    mkt_fmt = workbook.add_format(
        {"bg_color": "#FFF2CC", "border": 1, "num_format": "#,##0.00"}
    )
    mkt_money_fmt = workbook.add_format(
        {"bg_color": "#FFF2CC", "border": 1, "num_format": "$#,##0.00"}
    )

    # ⚪ 灰色: 公式自动计算结果 (不可填)
    calc_fmt = workbook.add_format(
        {
            "bg_color": "#F2F2F2",
            "font_color": "#404040",
            "border": 1,
            "num_format": "#,##0.00",
        }
    )
    money_calc_fmt = workbook.add_format(
        {
            "bg_color": "#F2F2F2",
            "font_color": "#404040",
            "border": 1,
            "num_format": "$#,##0",
        }
    )
    mass_calc_fmt = workbook.add_format(
        {
            "bold": True,
            "bg_color": "#F2F2F2",
            "border": 1,
            "num_format": "#,##0",
            "font_color": "#003366",
        }
    )
    final_fmt = workbook.add_format(
        {
            "bold": True,
            "bg_color": "#FFC7CE",
            "font_color": "#9C0006",
            "border": 1,
            "num_format": "$#,##0.00",
        }
    )

    # --- 设置列宽 ---
    worksheet.set_column("A:A", 60)
    worksheet.set_column("B:D", 24)

    # --- 图例说明区 (Row 0-1) ---
    legend_title = workbook.add_format({"bold": True, "align": "right"})
    worksheet.write(0, 0, "Color Legend / 数据来源图例:", legend_title)
    worksheet.write(0, 1, "文献基准 (NE/BatPaC)", lit_fmt)
    worksheet.write(0, 2, "工艺假设与物理参数", usr_fmt)
    worksheet.write(0, 3, "市场宏观变量 (价格/工资)", mkt_fmt)
    worksheet.write(1, 0, "Calculation Legend:", legend_title)
    worksheet.write(1, 1, "模型自动计算结果", calc_fmt)

    # --- 主表头 (Row 3) ---
    headers = [
        "Sequential Process & Cost Breakdown",
        "SHO (Baseline)",
        "Sulfide (LPSC)",
        "Halide (LZCO)",
    ]
    for col, text in enumerate(headers):
        worksheet.write(3, col, text, header_fmt)

    # ==========================================
    # 步骤 1: GWh 产能需求逆推 (基于 NE 2024)
    # ==========================================
    worksheet.write(4, 0, "Step 1: Gigafactory Demand Back-calculation", sub_header_fmt)
    step1_params = [
        ("Target Battery Capacity (GWh/year)", 1, 1, 1, usr_fmt),
        ("Base Active Area per GWh (Mm2/GWh)", 5.62857, 5.62857, 5.62857, lit_fmt),
        ("Cathode Areal Capacity (mAh/cm2)", 5.4, 5.4, 5.4, lit_fmt),
        ("CAM (NCM811) Specific Capacity (mAh/g)", 210, 210, 210, lit_fmt),
        ("Cathode CAM Mass Fraction", 0.813, 0.813, 0.813, lit_pct_fmt),
        ("Cathode Catholyte (SE) Mass Fraction", 0.141, 0.141, 0.141, lit_pct_fmt),
        ("Separator Thickness (μm)", 30, 30, 30, usr_fmt),
        ("SE Theoretical Density (g/cm3)", 1.87, 1.87, 2.20, usr_fmt),
    ]
    for r, data in enumerate(step1_params, start=5):
        worksheet.write(r, 0, data[0])
        for c in range(1, 4):
            worksheet.write_number(r, c, data[c], data[4])

    # 自动计算: 物料需求
    cols = ["B", "C", "D"]
    for i, col in enumerate(cols):
        worksheet.write(13, 0, ">> Total Active Area Required (Mm2)")
        worksheet.write(13, i + 1, f"={col}6*{col}7", calc_fmt)
        worksheet.write(14, 0, ">> Calculated Catholyte Loading (mg/cm2)")
        worksheet.write(14, i + 1, f"=({col}8/{col}9*1000)*({col}11/{col}10)", calc_fmt)
        worksheet.write(15, 0, "[=] TOTAL SE MASS REQUIRED (kg/year)")
        worksheet.write(
            15,
            i + 1,
            f"=({col}14*{col}12*{col}13*1000)+({col}14*{col}15*10000)",
            mass_calc_fmt,
        )

    # ==========================================
    # 步骤 2: 合成工艺与设备配置
    # ==========================================
    worksheet.write(17, 0, "Step 2: Synthesis Equipment Configuration", sub_header_fmt)
    step2_params = [
        ("Single Unit Max Throughput (kg/year)", 2500000, 2500000, 132000, usr_fmt),
        ("Single Unit Base Cost ($)", 1500000, 1500000, 1500000, usr_money_fmt),
        ("Unit Active Footprint (m2/unit)", 60, 60, 15, usr_fmt),
        ("Facility Clearance Multiplier", 3.0, 3.0, 3.0, usr_fmt),
        ("Equipment Installation Lang Factor", 3.0, 3.0, 3.0, lit_fmt),
        ("Equipment Depreciation Period (Years)", 10, 10, 10, lit_fmt),
    ]
    for r, data in enumerate(step2_params, start=18):
        worksheet.write(r, 0, data[0])
        for c in range(1, 4):
            worksheet.write_number(r, c, data[c], data[4])

    # 自动计算: 舰队与面积
    for i, col in enumerate(cols):
        worksheet.write(24, 0, ">> Equipment Fleet Size (Units)")
        worksheet.write(24, i + 1, f"=ROUNDUP({col}16/{col}19, 0)", calc_fmt)
        worksheet.write(25, 0, ">> Actual Facility Area Required (m2)")
        worksheet.write(25, i + 1, f"={col}25*{col}21*{col}22", calc_fmt)
        worksheet.write(26, 0, "[=] Total Installed Eq. CapEx ($)")
        worksheet.write(26, i + 1, f"={col}25*{col}20*{col}23", money_calc_fmt)

    # ==========================================
    # 步骤 3: 厂房与环境控制基建 (基于 BatPaC)
    # ==========================================
    worksheet.write(
        28, 0, "Step 3: Facility & Environment Infrastructure", sub_header_fmt
    )
    step3_params = [
        ("BatPaC Ref. Dry Room Area (m2)", 47400, 47400, 47400, lit_fmt),
        (
            "BatPaC Ref. Facility Cost ($)",
            457900000,
            457900000,
            457900000,
            lit_money_fmt,
        ),
        ("BatPaC Ref. HVAC Power (kW)", 29300, 29300, 29300, lit_fmt),
        ("Facility Scaling Exponent (p-factor)", 0.95, 0.95, 0.95, lit_fmt),
        ("Environment CapEx Penalty Multiplier", 1.0, 1.8, 3.0, usr_fmt),
        ("Environment Power Penalty Multiplier", 1.0, 3.5, 4.5, usr_fmt),
        ("Facility Depreciation Period (Years)", 15, 15, 15, lit_fmt),
        ("Annual Maintenance Rate (% of CapEx)", 0.0275, 0.0275, 0.0275, lit_pct_fmt),
    ]
    for r, data in enumerate(step3_params, start=29):
        worksheet.write(r, 0, data[0])
        for c in range(1, 4):
            worksheet.write_number(r, c, data[c], data[4])

    # 自动计算: 厂房造价与功率
    for i, col in enumerate(cols):
        worksheet.write(37, 0, ">> Environment HVAC Power (kW)")
        worksheet.write(
            37, i + 1, f"={col}32*(({col}26/{col}30)^{col}33)*{col}35", calc_fmt
        )
        worksheet.write(38, 0, "[=] Total Facility & Env. CapEx ($)")
        worksheet.write(
            38, i + 1, f"={col}31*(({col}26/{col}30)^{col}33)*{col}34", money_calc_fmt
        )

    # ==========================================
    # 步骤 4: 运营耗材、能源与人力配置
    # ==========================================
    worksheet.write(
        40, 0, "Step 4: Operations, Energy & Labor Configuration", sub_header_fmt
    )
    step4_params = [
        ("Operating Days per Year", 320, 320, 320, lit_fmt),
        ("Industrial Electricity Price ($/kWh)", 0.04, 0.04, 0.04, mkt_money_fmt),
        ("Process Energy Intensity (kWh/kg)", 2.5, 2.5, 12.0, usr_fmt),
        ("Direct Labor Hourly Wage ($/hour)", 25.00, 25.00, 25.00, mkt_money_fmt),
        ("Direct Labor: Workers per Unit per Shift", 0.2, 0.2, 1.0, usr_fmt),
        ("BatPaC Ref. HVAC Labor Hours (hrs/yr)", 10000, 10000, 10000, lit_fmt),
        (
            "Bill of Materials (BOM) Precursor Cost ($/kg)",
            36.00,
            45.00,
            30.00,
            mkt_money_fmt,
        ),
    ]
    for r, data in enumerate(step4_params, start=41):
        worksheet.write(r, 0, data[0])
        for c in range(1, 4):
            worksheet.write_number(r, c, data[c], data[4])

    # 自动计算: 年度费用
    for i, col in enumerate(cols):
        worksheet.write(
            48, 0, ">> Process Direct Labor (hrs/yr)"
        )  # 舰队数 * 每班人数 * 3班 * 年天数 * 8小时
        worksheet.write(48, i + 1, f"={col}25*{col}45*3*{col}42*8", calc_fmt)
        worksheet.write(49, 0, ">> HVAC/Facility Labor (hrs/yr)")  # 按面积缩放
        worksheet.write(49, i + 1, f"={col}47*(({col}26/{col}30)^{col}33)", calc_fmt)
        worksheet.write(50, 0, "[=] Total Annual Labor Cost ($/yr)")
        worksheet.write(50, i + 1, f"=({col}49+{col}50)*{col}44", money_calc_fmt)

    # ==========================================
    # 步骤 5: 最终折旧分摊与成本汇总 ($/kg)
    # ==========================================
    worksheet.write(
        52, 0, "Step 5: FINAL AMORTIZED COST SUMMARY ($/kg)", calc_header_fmt
    )
    for i, col in enumerate(cols):
        worksheet.write(53, 0, "[+] Equipment Depreciation ($/kg)")
        worksheet.write(
            53, i + 1, f"={col}27/({col}24*{col}16)", calc_fmt
        )  # EqCapEx / (10yr * Mass)

        worksheet.write(54, 0, "[+] Facility Depreciation ($/kg)")
        worksheet.write(
            54, i + 1, f"={col}39/({col}36*{col}16)", calc_fmt
        )  # FacCapEx / (15yr * Mass)

        worksheet.write(55, 0, "[+] Direct Process Energy ($/kg)")
        worksheet.write(
            55, i + 1, f"={col}44*{col}43", calc_fmt
        )  # Intensity * ElectPrice

        worksheet.write(56, 0, "[+] Environment HVAC Energy ($/kg)")
        worksheet.write(56, i + 1, f"=({col}38*24*{col}42*{col}43)/{col}16", calc_fmt)

        worksheet.write(57, 0, "[+] Facility Maintenance (BatPaC 2.75%) ($/kg)")
        worksheet.write(57, i + 1, f"=({col}27+{col}39)*{col}37/{col}16", calc_fmt)

        worksheet.write(58, 0, "[+] Direct & Indirect Labor ($/kg)")
        worksheet.write(58, i + 1, f"={col}51/{col}16", calc_fmt)

        worksheet.write(59, 0, "[+] Raw Materials (BOM) ($/kg)")
        worksheet.write(59, i + 1, f"={col}48", calc_fmt)

        worksheet.write(61, 0, "TOTAL SYNTHESIS COST ($/kg)")
        worksheet.write(61, i + 1, f"=SUM({col}54:{col}60)", final_fmt)

    workbook.close()
    print("Excel file 'Process_Flow_TEA_Model_V6.xlsx' generated successfully!")


if __name__ == "__main__":
    create_process_flow_tea_excel()
