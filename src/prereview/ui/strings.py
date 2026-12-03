# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Ray Shi
"""Plain-language titles and "why it matters" for every rule, in English and Traditional Chinese.

Rule messages (with their numbers) stay in English for now; the title and the reason are what a reader
needs first, so those are bilingual. Keys are matched by longest prefix of the rule code.
"""

from __future__ import annotations

from typing import Dict

# code prefix -> {"zh": title, "why_en": ..., "why_zh": ...}
RULES: Dict[str, Dict[str, str]] = {
    "HEALTH-RUN": {"zh": "模擬是否跑完",
                   "why_en": "A run that stopped early leaves results that look complete but are not. Nothing else can be trusted until every run finishes.",
                   "why_zh": "模擬中途停掉時，結果檔看起來完整，其實不是。每個模型都跑完之前，其他數字都不能用。"},
    "HEALTH-SQL": {"zh": "結果檔是否可讀",
                   "why_en": "The review reads EnergyPlus's SQL output. Without it only the error file can be checked.",
                   "why_zh": "檢查靠 EnergyPlus 的 SQL 輸出。沒有它就只能看錯誤檔。"},
    "HEALTH-YEAR": {"zh": "是否模擬整年 8,760 小時",
                    "why_en": "Appendix G compares annual energy. A partial year understates both models and is rejected outright.",
                    "why_zh": "Appendix G 比的是全年耗能。只跑部分月份會讓兩個模型都偏低，送審會直接被退。"},
    "HEALTH-SEVERE": {"zh": "嚴重錯誤",
                      "why_en": "Severe errors mean EnergyPlus changed or ignored part of the input to keep going. The results describe a different building from the one you entered.",
                      "why_zh": "出現嚴重錯誤代表 EnergyPlus 為了繼續跑，改掉或略過了部分輸入。算出來的已經不是你輸入的那棟建築。"},
    "HEALTH-WARMUP": {"zh": "暖機是否收斂",
                      "why_en": "If warm-up does not converge, the first days start from wrong temperatures and loads.",
                      "why_zh": "暖機沒有收斂時，模擬一開始的溫度和負荷就是錯的。"},
    "HEALTH": {"zh": "模擬健康", "why_en": "Warnings point at inputs EnergyPlus had to interpret. Most are harmless; the ones listed here change results.",
               "why_zh": "警告代表 EnergyPlus 必須自行解讀某些輸入。大部分無害，這裡列的是會影響結果的。"},
    "UMLH-300": {"zh": "未滿足負荷時數是否在 300 小時內",
                 "why_en": "Hours when a zone is outside its setpoint mean the system does not deliver the comfort the energy figure assumes. Above 300 hours the model is not accepted, and widening the tolerance only hides the cause.",
                 "why_zh": "房間溫度偏離設定值的時數，代表系統沒有達到耗能數字所假設的舒適度。超過 300 小時模型不會被接受；放寬容許範圍只是把原因藏起來。"},
    "UMLH-TOL": {"zh": "未滿足時數的判定容許範圍",
                 "why_en": "A tolerance wider than the default makes unmet hours look smaller without fixing anything, and reviewers check it.",
                 "why_zh": "把容許範圍調得比預設寬，時數會變好看但問題還在，而且審查委員會查這個設定。"},
    "SIZE-DD": {"zh": "設計日是否符合當地氣候",
                "why_en": "Equipment is sized on the design days. Design days from another climate give undersized or oversized equipment for the whole year.",
                "why_zh": "設備容量是照設計日算的。用到別的氣候的設計日，整年的設備不是太小就是太大。"},
    "CONS-PEOPLE": {"zh": "人員：兩個模型是否一致", "why_en": "Occupancy drives ventilation and cooling load. It must be identical in both models, or the saving is partly an artefact.",
                    "why_zh": "人數會影響新風量和冷負荷。兩個模型必須相同，否則節能量有一部分是假的。"},
    "CONS-PLUG": {"zh": "設備用電：兩個模型是否一致", "why_en": "Receptacle and process loads are not a design measure. A difference inflates or deflates the saving and is one of the first things reviewers compare.",
                  "why_zh": "插座和製程用電不是節能手法。兩邊不同會灌水或低估節能量，也是委員最先比對的項目。"},
    "CONS-TSTAT": {"zh": "溫控設定：兩個模型是否一致", "why_en": "Different setpoints mean the two buildings are not held to the same comfort, so their energy cannot be compared.",
                   "why_zh": "溫度設定不同，等於兩棟建築的舒適標準不同，耗能就不能比。"},
    "CONS-HVAC-SCHED": {"zh": "空調運轉時間：兩個模型是否一致", "why_en": "Running hours scale fan and conditioning energy directly.",
                        "why_zh": "運轉時數會直接放大或縮小風機和空調耗能。"},
    "CONS-INFIL": {"zh": "滲透：兩個模型是否一致", "why_en": "Infiltration is a load both models must share unless an exception is documented.",
                   "why_zh": "滲透是兩個模型必須共用的負荷，除非有文件說明的例外。"},
    "CONS-LSCHED": {"zh": "照明時程：兩個模型是否一致", "why_en": "Lighting credit comes from power and controls, not from a shorter schedule.",
                    "why_zh": "照明的節能來自功率和控制，不是把時程改短。"},
    "CONS-OA": {"zh": "新風量：兩個模型是否一致", "why_en": "Outdoor air must match between the models (and with the ventilation credit), apart from documented demand control.",
                "why_zh": "兩個模型的新風量必須一致（也要跟通風相關 credit 一致），除非是有文件的需量控制。"},
    "CONS-SITE": {"zh": "氣象檔和模擬設定：是否一致", "why_en": "Different weather, version or timestep makes any difference between the models meaningless.",
                  "why_zh": "氣象檔、版本或時間步長不同，兩個模型的差異就沒有意義。"},
    "CONS": {"zh": "兩個模型應一致的項目", "why_en": "Anything that is not an efficiency measure must be the same in both models.",
             "why_zh": "不屬於節能手法的項目，兩個模型必須相同。"},
    "BASE-ROTATION": {"zh": "Baseline 是否做四個方位", "why_en": "The baseline is the average of four orientations so that the proposed design gets credit, or blame, for its orientation.",
                      "why_zh": "Baseline 取四個方位的平均，設計案的座向好壞才會反映在成績上。"},
    "BASE-WWR": {"zh": "Baseline 開窗率", "why_en": "The baseline's window area follows the standard, not the design. Too much glass in the baseline inflates the saving.",
                 "why_zh": "Baseline 的開窗面積依規範決定，不是照設計。Baseline 玻璃太多會灌水節能量。"},
    "BASE-SKYLIGHT": {"zh": "Baseline 天窗比例", "why_en": "Same principle as windows, for skylights.", "why_zh": "跟開窗率同樣的道理，對象是天窗。"},
    "BASE-SYSTEM": {"zh": "Baseline 空調系統類型", "why_en": "The baseline system type is prescribed by building type, size and heat source (or climate). A wrong type changes every HVAC end use.",
                    "why_zh": "Baseline 的空調系統類型由建築類型、規模、熱源（或氣候）決定。選錯會讓所有空調相關耗能都不對。"},
    "BASE-FAN": {"zh": "Baseline 風機功率", "why_en": "Baseline fan power is a formula of the design airflow. Left at a default, it is usually too low, which shrinks your saving; set too high, it inflates it.",
                 "why_zh": "Baseline 風機功率是設計風量的公式。留預設值通常偏低，會吃掉你的節能量；設太高則是灌水。"},
    "BASE-PUMP": {"zh": "Baseline 水泵功率", "why_en": "Baseline pump power is fixed per unit of design flow.", "why_zh": "Baseline 水泵功率是每單位設計流量的固定值。"},
    "BASE-ENVELOPE": {"zh": "Baseline 屋頂和外牆 U 值", "why_en": "The baseline envelope is one prescribed assembly per climate zone. Carrying the design's walls into the baseline removes the envelope's contribution.",
                      "why_zh": "Baseline 外殼是各氣候區規定的構造。把設計案的牆帶進 baseline，外殼的貢獻就消失了。"},
    "BASE-LPD": {"zh": "Baseline 照明功率密度", "why_en": "Baseline lighting comes from the standard's table. Copying the design's lighting into the baseline gives zero lighting saving.",
                 "why_zh": "Baseline 照明來自規範的表。把設計案的照明複製過去，照明節能量就是零。"},
    "LEED-PROCESS": {"zh": "製程負荷佔比", "why_en": "Reviewers question an unusually low share of process energy.", "why_zh": "製程耗能佔比偏低時，委員會提出質疑。"},
    "PRE": {"zh": "模擬前檢查", "why_en": "Caught before the run, this costs a minute instead of a full set of simulations.",
            "why_zh": "在跑之前抓到，只花一分鐘；跑完才發現就是整套重跑。"},
}


def for_rule(rule_id: str) -> Dict[str, str]:
    best = ""
    for k in RULES:
        if rule_id.startswith(k) and len(k) > len(best):
            best = k
    return RULES.get(best, {})
