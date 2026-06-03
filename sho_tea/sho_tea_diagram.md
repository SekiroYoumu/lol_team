``` mermaid
graph TD
    subgraph Input_and_Data ["Step 1: Input & Data"]
        Target_Capacity[rounded rectangleTarget GWh Capacity] --> Start
        Start[ rounded rectangleStart]
        
        subgraph NE_2024_Data ["🔵 NE 2024 Data (Separator & Catholyte)"]
            Areal_Capacity[Areal Capacity: 5.4 mAh/cm²]
            CAM_Specific_Capacity[CAM Specific Capacity: 210 mAh/g]
            CAM_wt[CAM: 81.3 wt%]
            Catholyte_wt[Catholyte (SE): 14.1 wt%]
            Separator_t[Separator Thickness: 30 µm]
            Base_Area[Base Area per GWh: 5.62857 Mm²/GWh]
        end
        
        subgraph BatPaC_v50_Data ["🔵 BatPaC v5.0 Data (Facility & General)"]
            Ref_Area[Reference Area: 47,400 m²]
            Ref_Cost[Reference Cost: $457.9M]
            Ref_Power[Reference Power: 29,300 kW]
            Ref_Hours[Reference HVAC Hours: 10,000 hrs/yr]
            Scaling_Exp_F[Facility Scaling Exponent: 0.95]
            Scaling_Exp_P[Power Scaling Exponent: 0.95]
            Lang_Factor[Lang Factor: 3.0]
            Maint_Rate[Maintenance Rate: 2.75% of CapEx/yr]
            Days_per_Year[Operating Days/yr: 320]
            Eq_Deprec_Years[Equipment Depreciation: 10 yrs]
            Fac_Deprec_Years[Facility Depreciation: 15 yrs]
        end
        
        subgraph Market_Macro_Data ["🟡 Market & Macro Variables"]
            Elect_Price[Electricity Price: $0.04/kWh]
            Wage[Labor Wage: $25/hour]
            BOM_Cost[BOM Precursor Cost: $/kg]
        end
        
        subgraph User_Assumptions ["🟢 User Process & Technology Assumptions"]
            SHO_Density[SHO Density: 1.87 g/cm³]
            LZCO_Density[LZCO Density: 2.20 g/cm³]
            SHO_Throughput[SHO Single Throughput: 2.5 kt/yr]
            LZCO_Throughput[LZCO Single Throughput: 132 t/yr]
            SHO_Workers[SHO Workers/Unit/Shift: 0.2]
            LZCO_Workers[LZCO Workers/Unit/Shift: 1.0]
            SHO_Footprint[SHO Unit Footprint: 60 m²/unit]
            LZCO_Footprint[LZCO Unit Footprint: 15 m²/unit]
            Clearance_Mult[Clearance Multiplier: 3.0]
            Process_Intensity[Process Energy Intensity: kWh/kg]
            CapEx_Penalty_Mult[CapEx Penalty Multiplier: 1.0, 1.8, 3.0]
            Power_Penalty_Mult[Power Penalty Multiplier: 1.0, 3.5, 4.5]
        end
    end
    
    subgraph Calculation_Stages ["⚪ Step 2: Processing & Calculations"]
        Start --> SE_Mass
        
        subgraph SE_Mass ["SE Mass Required"]
            Total_Area[parallelogramCalculate Total Area]
            Catholyte_Loading[ parallelo...Calculate Catholyte Loading]
            Catholyte_Mass[ parallelo...Calculate Catholyte Mass]
            Separator_Mass[ parallelo...Calculate Separator Mass]
            Total_SE_Mass[parallelogramTOTAL SE MASS REQUIRED kg/year]
            
            Base_Area --> Total_Area
            Target_Capacity --> Total_Area
            
            Areal_Capacity --> Catholyte_Loading
            CAM_Specific_Capacity --> Catholyte_Loading
            CAM_wt --> Catholyte_Loading
            Catholyte_wt --> Catholyte_Loading
            
            Total_Area --> Catholyte_Mass
            Catholyte_Loading --> Catholyte_Mass
            
            Total_Area --> Separator_Mass
            Separator_t --> Separator_Mass
            SHO_Density --> Separator_Mass
            LZCO_Density --> Separator_Mass
            
            Catholyte_Mass --> Total_SE_Mass
            Separator_Mass --> Total_SE_Mass
        end
        
        SE_Mass --> Eq_Config
        
        subgraph Eq_Config ["Equipment Configuration"]
            Fleet_Size[parallelogramCalculate Fleet Size Units]
            Act_Fac_Area[ parallelo...Calculate Facility Area m²]
            HVAC_Power[ parallelo...Calculate HVAC Power kW]
            Eq_CapEx[parallelogramCalculate Equipment CapEx $]
            Fac_CapEx[ parallelo...Calculate Facility CapEx $]
            
            Total_SE_Mass --> Fleet_Size
            SHO_Throughput --> Fleet_Size
            LZCO_Throughput --> Fleet_Size
            
            Fleet_Size --> Act_Fac_Area
            SHO_Footprint --> Act_Fac_Area
            LZCO_Footprint --> Act_Fac_Area
            Clearance_Mult --> Act_Fac_Area
            
            Act_Fac_Area --> HVAC_Power
            Ref_Area --> HVAC_Power
            Ref_Power --> HVAC_Power
            Scaling_Exp_P --> HVAC_Power
            Power_Penalty_Mult --> HVAC_Power
            
            Fleet_Size --> Eq_CapEx
            Lang_Factor --> Eq_CapEx
            # add equipment unit cost data to input and then link here
            
            Act_Fac_Area --> Fac_CapEx
            Ref_Area --> Fac_CapEx
            Ref_Cost --> Fac_CapEx
            Scaling_Exp_F --> Fac_CapEx
            CapEx_Penalty_Mult --> Fac_CapEx
        end
        
        Eq_Config --> OpEx_Deprec
        
        subgraph OpEx_Deprec ["OpEx & Depreciation Calculations"]
            Direct_Labor_hrs[ parallelo...Calculate Direct Labor hrs/yr]
            HVAC_Labor_hrs[ parallelo...Calculate HVAC Labor hrs/yr]
            Total_Labor_Cost[parallelogramCalculate Total Labor Cost $/yr]
            HVAC_Energy_Cost[ parallelo...Calculate HVAC Energy $/yr]
            Maint_Cost[ parallelo...Calculate Maintenance $/yr]
            
            Fleet_Size --> Direct_Labor_hrs
            SHO_Workers --> Direct_Labor_hrs
            LZCO_Workers --> Direct_Labor_hrs
            Days_per_Year --> Direct_Labor_hrs
            
            Act_Fac_Area --> HVAC_Labor_hrs
            Ref_Area --> HVAC_Labor_hrs
            Ref_Hours --> HVAC_Labor_hrs
            Scaling_Exp_F --> HVAC_Labor_hrs
            
            Direct_Labor_hrs --> Total_Labor_Cost
            HVAC_Labor_hrs --> Total_Labor_Cost
            Wage --> Total_Labor_Cost
            
            HVAC_Power --> HVAC_Energy_Cost
            Elect_Price --> HVAC_Energy_Cost
            Days_per_Year --> HVAC_Energy_Cost
            
            Eq_CapEx --> Maint_Cost
            Fac_CapEx --> Maint_Cost
            Maint_Rate --> Maint_Cost
            
            Deprec_Summary[ rounded rectangleCalculate Depreciation & OpEx per kg]
            
            Eq_CapEx --> Deprec_Summary
            Eq_Deprec_Years --> Deprec_Summary
            Total_SE_Mass --> Deprec_Summary
            
            Fac_CapEx --> Deprec_Summary
            Fac_Deprec_Years --> Deprec_Summary
            
            Process_Intensity --> Deprec_Summary
            Elect_Price --> Deprec_Summary
            
            HVAC_Energy_Cost --> Deprec_Summary
            
            Maint_Cost --> Deprec_Summary
            
            Total_Labor_Cost --> Deprec_Summary
            
            BOM_Cost --> Deprec_Summary
        end
    end
    
    subgraph Output_Cost_Summary ["Step 3: Output Cost Summary ($/kg)"]
        Deprec_Summary --> Final_Cost[ paralle...TOTAL SYNTHESIS COST $/kg]
    end

    classDef rounded_rect fill:#fff,stroke:#333,stroke-width:2px,rx:5,ry:5;
    classDef rect fill:#fff,stroke:#333,stroke-width:2px;
    classDef parallelogram fill:#fff,stroke:#333,stroke-width:2px;
    classDef start fill:#f9f,stroke:#333,stroke-width:2px;
    classDef final_cost fill:#ffc7ce,stroke:#9c0006,stroke-width:2px,font_color:#9c0006;
    classDef lithology fill:#DEEBF7,stroke:#333,stroke-width:1px;
    classDef user_process fill:#E2EFDA,stroke:#333,stroke-width:1px;
    classDef market_macro fill:#FFF2CC,stroke:#333,stroke-width:1px;
    classDef calculated_output fill:#D9EDF7,stroke:#333,stroke-width:1px,font_color:#003366;
    
    class Target_Capacity, Start, dep_sum_rounded rounded_rect;
    class Total_Area, Catholyte_Loading, Catholyte_Mass, Separator_Mass, Total_SE_Mass, Fleet_Size, Act_Fac_Area, HVAC_Power, Eq_CapEx, Fac_CapEx, Direct_Labor_hrs, HVAC_Labor_hrs, Total_Labor_Cost, HVAC_Energy_Cost, Maint_Cost parallelogram;
    class dep_sum_rounded rounded_rect;
    class Final_Cost final_cost;
    class Start start;
    class Areal_Capacity, CAM_Specific_Capacity, CAM_wt, Catholyte_wt, Separator_t, Base_Area, Ref_Area, Ref_Cost, Ref_Power, Ref_Hours, Scaling_Exp_F, Scaling_Exp_P, Lang_Factor, Maint_Rate, Days_per_Year, Eq_Deprec_Years, Fac_Deprec_Years lithology;
    class SHO_Density, LZCO_Density, SHO_Throughput, LZCO_Throughput, SHO_Workers, LZCO_Workers, SHO_Footprint, LZCO_Footprint, Clearance_Mult, Process_Intensity, CapEx_Penalty_Mult, Power_Penalty_Mult user_process;
    class Elect_Price, Wage, BOM_Cost market_macro;
    class Total_SE_Mass calculated_output;
```