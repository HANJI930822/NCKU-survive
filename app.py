import streamlit as st
import datetime
from datetime import timedelta
import calendar
import random

# ==========================================
# 1. 遊戲資料庫 (Config & Databases)
# ==========================================

START_DATE = datetime.datetime(2025, 8, 27, 8, 0)
MIDTERM_START = datetime.datetime(2025, 11, 3, 0, 0)

LOCATIONS = {
    # 核心區域
    "宿舍": {"學校": 15, "育樂街": 5, "台南車站": 20, "圖書館": 20, "南紡": 35},
    "學校": {"宿舍": 15, "育樂街": 5, "台南車站": 15, "圖書館": 5, "南紡": 30},
    "育樂街": {"宿舍": 5, "學校": 5, "台南車站": 10},
    "圖書館": {"學校": 5, "宿舍": 20, "台南車站": 20}, # K館，適合讀書
    
    # 交通樞紐與遠處
    "台南車站": {"學校": 15, "宿舍": 20, "南紡": 20, "安平": 50, "育樂街": 10},
    "南紡": {"台南車站": 20, "宿舍": 35},
    "安平": {"台南車站": 50}, # 觀光區，很遠
    
    # 夜市 (動態地點，設定返回路徑)
    "大東夜市": {"台南車站": 25, "宿舍": 15},
    "花園夜市": {"台南車站": 30},
    "武聖夜市": {"台南車站": 30}
}

VEHICLES_CONFIG = {
    "走路": {"speed": 1.0, "desc": "慢，免費"},
    "腳踏車": {"speed": 2.0, "desc": "校內王者"},
    "機車": {"speed": 5.0, "desc": "校外神速"}
}

ITEMS = {
    # --- 飲食區 (回復體力) ---
    "茶葉蛋": {"price": 13, "effect": "energy", "val": 5, "desc": "便宜又營養，省錢首選"},
    "礦泉水": {"price": 20, "effect": "energy", "val": 2, "desc": "多喝水沒事，沒事多喝水"},
    "御飯糰": {"price": 30, "effect": "energy", "val": 10, "desc": "鮪魚口味，簡單解決一餐"},
    "提神飲料": {"price": 35, "effect": "energy", "val": 15, "desc": "熬夜趕報告必備"},
    "國民便當": {"price": 89, "effect": "energy", "val": 40, "desc": "有肉有菜，CP值高"},
    "全糖珍奶": {"price": 60, "effect": "energy", "val": 25, "desc": "台南人的血液，心情+10"},
    "牛肉湯": {"price": 150, "effect": "energy", "val": 60, "desc": "台南早餐霸主，回血超快"},
    
    # --- 學用品區 (輔助技能/考試) ---
    "原子筆": {"price": 15, "effect": "sanity", "val": 2, "desc": "考試時筆斷水就慘了"},
    "筆記本": {"price": 40, "effect": "sanity", "val": 5, "desc": "上課抄筆記用"},
    "歐趴糖": {"price": 100, "effect": "sanity", "val": 15, "desc": "期中考前吃，祈禱不被當"},
    "工程計算機": {"price": 600, "effect": "sanity", "val": 0, "desc": "理組神兵，沒有它工數必死 (持有時數學經驗加成)"},
    "原文書": {"price": 1200, "effect": "sanity", "val": 0, "desc": "雖然看不懂，但拿著就覺得變聰明 (語言經驗加成)"},
    
    # --- 生活用品與雜貨 ---
    "衛生紙": {"price": 25, "effect": "sanity", "val": 1, "desc": "生活必需品"},
    "雨傘": {"price": 150, "effect": "sanity", "val": 5, "desc": "避免隨機事件淋雨扣體力"},
    "腳踏車大鎖": {"price": 200, "effect": "sanity", "val": 0, "desc": "降低腳踏車被偷/拖吊的機率"},
    "普拿疼": {"price": 180, "effect": "energy", "val": 10, "desc": "頭痛時吃一顆"},
    
    # --- 奢侈品與娛樂 (大幅提升心情/特殊效果) ---
    "Switch": {"price": 9000, "effect": "sanity", "val": 100, "desc": "宿舍神器，社交值UP"},
    "蘋果筆電": {"price": 40000, "effect": "sanity", "val": 50, "desc": "星巴克入場券，程式效率UP"},
    "機車": {"price": 60000, "effect": "transport", "val": 0, "desc": "沒有機車就像沒有腳 (購買後解鎖)"}
}

# 15種社團
CLUBS = {
    # 運動類
    "籃球系隊": {"skill": "體能", "exp": 60, "energy": 35, "desc": "高強度訓練"},
    "排球社": {"skill": "體能", "exp": 50, "energy": 30, "desc": "團隊合作練殺球"},
    "登山社": {"skill": "體能", "exp": 80, "energy": 50, "desc": "週末征服百岳"},
    "國標舞社": {"skill": "藝術與表達", "exp": 50, "energy": 30, "desc": "優雅的社交舞"},
    
    # 音樂藝術類
    "吉他社": {"skill": "藝術與表達", "exp": 40, "energy": 20, "desc": "自彈自唱文青風"},
    "熱音社": {"skill": "藝術與表達", "exp": 45, "energy": 25, "desc": "組樂團，搖滾魂"},
    "攝影社": {"skill": "藝術與表達", "exp": 40, "energy": 25, "desc": "外拍捕捉光影"},
    "魔術社": {"skill": "藝術與表達", "exp": 40, "energy": 20, "desc": "練習手速與障眼法"},
    "動漫社": {"skill": "人文", "exp": 30, "energy": 10, "desc": "宅力覺醒，心靈祥和"},
    
    # 學術技能類
    "程式設計社": {"skill": "程式", "exp": 50, "energy": 25, "desc": "LeetCode 刷題"},
    "機器人社": {"skill": "程式", "exp": 40, "energy": 25, "desc": "軟硬體整合"},
    "證券研習社": {"skill": "商管", "exp": 40, "energy": 20, "desc": "學習K線與財報"},
    "模擬聯合國": {"skill": "語言", "exp": 60, "energy": 30, "desc": "全程英文辯論"},
    "天文社": {"skill": "物理", "exp": 40, "energy": 20, "desc": "觀星與物理計算"},
    "辯論社": {"skill": "社會科學", "exp": 60, "energy": 30, "desc": "邏輯思辨"},
    
    # 服務與休閒
    "桌遊社": {"skill": "社會科學", "exp": 30, "energy": 15, "desc": "策略博弈"},
    "調酒社": {"skill": "藝術與表達", "exp": 40, "energy": 25, "desc": "調製雞尾酒"},
    "親善大使": {"skill": "藝術與表達", "exp": 50, "energy": 30, "desc": "接待外賓，訓練儀態"},
    "流浪動物志工": {"skill": "人文", "exp": 40, "energy": 30, "desc": "照顧校園狗狗貓貓"},
    "美食社": {"skill": "體能", "exp": 10, "energy": -20, "desc": "吃遍台南 (回復體力但扣錢)"}
}
NPCS = {
    "小雅": {
        "desc": "氣質系系花，喜歡藝術與閱讀。",
        "location_schedule": {8: "學校", 12: "育樂街", 14: "圖書館", 18: "南紡", 22: "宿舍"},
        "fav_stat": "藝術與表達", "fav_item": "全糖珍奶", "personality": ["溫柔"]
    },
    "凱文": {
        "desc": "陽光籃球隊長，總是充滿活力。",
        "location_schedule": {8: "學校", 15: "學校", 18: "育樂街", 20: "宿舍"},
        "fav_stat": "體能", "fav_item": "提神飲料", "personality": ["熱血"]
    },
    "阿宅學長": {
        "desc": "程式大神，住實驗室。",
        "location_schedule": {8: "學校", 12: "學校", 18: "學校", 23: "宿舍"},
        "fav_stat": "程式", "fav_item": "工程計算機", "personality": ["內向"]
    },
    "魔鬼教授": {
        "desc": "傳說中的大刀，眼神可以殺人。",
        "location_schedule": {9: "學校", 17: "學校", 18: "台南車站"}, # 準時下班
        "fav_stat": "數學", "fav_item": "原文書", "personality": ["嚴肅"]
    },
    "宿管阿姨": {
        "desc": "掌握宿舍生殺大權，喜歡有禮貌的孩子。",
        "location_schedule": {8: "宿舍", 22: "宿舍"},
        "fav_stat": "人文", "fav_item": "國民便當", "personality": ["熱情"]
    },
    "小黑 (校狗)": {
        "desc": "成大校園霸主，比校長還大。",
        "location_schedule": {8: "學校", 12: "育樂街", 14: "圖書館", 18: "學校"},
        "fav_stat": "體能", "fav_item": "御飯糰", "personality": ["貪吃"]
    },
    "Sakura": {
        "desc": "日本交換學生，中文不太好。",
        "location_schedule": {10: "學校", 14: "安平", 18: "大東夜市"},
        "fav_stat": "語言", "fav_item": "全糖珍奶", "personality": ["溫柔"]
    }
}

# --- 簡易 AI 對話生成器 ---
def generate_npc_dialogue(npc_name, relation_lv):
    npc = NPCS[npc_name]
    p_type = npc["personality"][0] # 取得個性標籤
    
    # 語料庫 (根據個性與好感度組合)
    dialogues = {
        "溫柔": {
            0: ["你好...請問有什麼事嗎？", "你是那個...新來的同學吧？", "正在看這本書，很有趣呢。"],
            30: ["嘿！又見面了。", "這堂課好難喔，你聽得懂嗎？", "下次要不要一起去圖書館？"],
            60: ["看到你就覺得很安心。", "這週末有空嗎？想去看展覽。", "這是給你的筆記，希望能幫上忙。"],
            90: ["其實...我一直在等你。", "只要跟你在一起，去哪裡都好。", "你是這個世界上最懂我的人。"]
        },
        "熱血": {
            0: ["唷！同學，要不要打球？", "你看起來體格不錯喔！", "我是凱文，請多指教！"],
            30: ["嘿！剛才那球傳得不錯！", "走啦，去喝飲料！", "你也喜歡運動嗎？"],
            60: ["兄弟！有你在場上就是不一樣！", "下次比賽我們一組吧！", "這家店超好吃，我只帶熟人來的。"],
            90: ["你是我的最佳拍檔！", "沒有你，我可能會輸掉比賽...", "不管未來怎樣，我們都要一起衝！"]
        },
        "內向": {
            0: ["...你好。(繼續打code)", "借過一下...", "呃...有事嗎？"],
            30: ["這個 bug 我解很久了...", "你是說 Python 嗎？還不錯的語言。", "你也玩這個遊戲？"],
            60: ["這段程式碼寫得很漂亮...", "下次教你怎麼優化演算法。", "其實...我不討厭跟你聊天。"],
            90: ["除了電腦，你是我唯一感興趣的變數。", "系統顯示：我好像喜歡上你了。", "為了你，我可以把 Server 弄掛。"]
        }
    }
    
    # 根據目前好感度選擇區間
    level_key = 0
    if relation_lv >= 90: level_key = 90
    elif relation_lv >= 60: level_key = 60
    elif relation_lv >= 30: level_key = 30
    
    # 隨機挑選一句
    templates = dialogues.get(p_type, dialogues["溫柔"]) # 預設溫柔
    return random.choice(templates.get(level_key, ["..."]))

# 30個成大科系資料庫 (全科系必修設定版)
NCKU_MAJORS = {
    # --- 電機資訊學院 ---
    "電機工程學系": {
        "req": {"數學": 14, "自然": 14}, 
        "desc": "數學自然要頂標，爆肝保證。", 
        "compulsory": ["c1", "c2", "c13", "c14"] # 微積分, 普物, 電路學, 電子學
    },
    "資訊工程學系": {
        "req": {"數學": 14, "英文": 12}, 
        "desc": "邏輯與英文閱讀能力，天天寫扣。", 
        "compulsory": ["c1", "c3", "c11", "c12", "c15"] # 微積分, 計概, 線代, 離散, 資結
    },
    
    # --- 工學院 ---
    "機械工程學系": {
        "req": {"數學": 12, "自然": 13}, 
        "desc": "黑手變工程師，力學是基礎。", 
        "compulsory": ["c1", "c2", "c9", "c16"] # 微積分, 普物, 工數, 工程力學
    },
    "化學工程學系": {
        "req": {"自然": 14, "數學": 12}, 
        "desc": "化工不是化學，物理數學也要好。", 
        "compulsory": ["c1", "c2", "c21", "c17"] # 微積分, 普物, 普化, 熱力學
    },
    "土木工程學系": {
        "req": {"數學": 12, "自然": 12}, 
        "desc": "力學基礎要穩，國家建設靠你。", 
        "compulsory": ["c1", "c2", "c16"] # 微積分, 普物, 工程力學
    },
    "水利及海洋工程學系": {
        "req": {"自然": 12}, 
        "desc": "與水共舞，流體力學很深奧。", 
        "compulsory": ["c1", "c2", "c18"] # 微積分, 普物, 流體力學
    },
    "材料科學及工程學系": {
        "req": {"自然": 13, "英文": 12}, 
        "desc": "半導體熱門科系，晶格背不完。", 
        "compulsory": ["c1", "c21", "c19", "c17"] # 微積分, 普化, 材料導論, 熱力學
    },
    "航空太空工程學系": {
        "req": {"數學": 13, "自然": 13}, 
        "desc": "飛向宇宙，流體力學是惡夢。", 
        "compulsory": ["c1", "c2", "c16", "c18"] # 微積分, 普物, 工程力學, 流體力學
    },
    "系統及船舶機電工程學系": {
        "req": {"自然": 12}, 
        "desc": "造船與機電整合，海上的霸主。", 
        "compulsory": ["c1", "c2", "c16", "c3"] # 微積分, 普物, 工程力學, 計概
    },

    # --- 理學院 ---
    "物理學系": {
        "req": {"自然": 15, "數學": 13}, 
        "desc": "探究宇宙真理，極需天賦。", 
        "compulsory": ["c1", "c2", "c24", "c9"] # 微積分, 普物, 量子物理, 工數(應數)
    },
    "化學系": {
        "req": {"自然": 14}, 
        "desc": "實驗衣是日常，有機化學很硬。", 
        "compulsory": ["c1", "c21", "c22"] # 微積分, 普化, 有機化學
    },
    "數學系": {
        "req": {"數學": 15}, 
        "desc": "只有數學，沒有其他，證明題地獄。", 
        "compulsory": ["c1", "c11", "c4"] # 微積分, 線代, 英文(讀原文書用)
    },
    "光電科學與工程學系": {
        "req": {"自然": 13, "數學": 12}, 
        "desc": "光學與電學的結合，南科最愛。", 
        "compulsory": ["c1", "c2", "c13", "c14"] # 微積分, 普物, 電路, 電子
    },

    # --- 管理學院 ---
    "工業與資訊管理學系": {
        "req": {"數學": 13, "英文": 12}, 
        "desc": "工管雙修，最佳化管理。", 
        "compulsory": ["c1", "c27", "c3", "c34"] # 微積分, 統計, 計概, 管理學
    },
    "企業管理學系": {
        "req": {"英文": 13, "社會": 12}, 
        "desc": "全方位管理人才，通才教育。", 
        "compulsory": ["c8", "c26", "c34", "c28"] # 經濟, 會計, 管理學, 行銷
    },
    "會計學系": {
        "req": {"數學": 12, "國文": 12}, 
        "desc": "精算財報，借貸法則要熟。", 
        "compulsory": ["c8", "c26", "c29"] # 經濟, 會計, 財管
    },
    "統計學系": {
        "req": {"數學": 14}, 
        "desc": "大數據時代的基石，數學要好。", 
        "compulsory": ["c1", "c27", "c11"] # 微積分, 統計, 線代
    },

    # --- 文學院 ---
    "中國文學系": {
        "req": {"國文": 15, "社會": 12}, 
        "desc": "博覽古今群書，文字的藝術。", 
        "compulsory": ["c5", "c36", "c44"] # 國文, 台灣歷史, 現代小說
    },
    "外國語文學系": {
        "req": {"英文": 15, "國文": 12}, 
        "desc": "聽說讀寫樣樣精通，文學與語言。", 
        "compulsory": ["c4", "c37", "c43"] # 英文, 西洋文學, 德文(二外)
    },
    "歷史學系": {
        "req": {"社會": 14, "國文": 12}, 
        "desc": "以古鑑今，史料分析。", 
        "compulsory": ["c36", "c37", "c5"] # 台灣歷史, 西洋文學, 國文
    },
    "台灣文學系": {
        "req": {"國文": 13, "社會": 13}, 
        "desc": "深耕本土文化，在地視野。", 
        "compulsory": ["c36", "c44", "c50"] # 台灣歷史, 現代小說, 服務學習
    },

    # --- 規劃與設計學院 ---
    "建築學系": {
        "req": {"數學": 12, "社會": 12}, 
        "desc": "熬夜做模型的爆肝系，物理也要會。", 
        "compulsory": ["c2", "c36", "c40"] # 普物(結構概念), 歷史, 藝術鑑賞
    },
    "工業設計學系": {
        "req": {"社會": 12, "英文": 12}, 
        "desc": "美感與實用的平衡，設計思考。", 
        "compulsory": ["c40", "c28", "c45"] # 藝術鑑賞, 行銷, 簡報技巧
    },
    "都市計劃學系": {
        "req": {"社會": 13, "數學": 11}, 
        "desc": "城市發展的規劃師。", 
        "compulsory": ["c8", "c32", "c27"] # 經濟, 社會學, 統計
    },

    # --- 生物科學與科技學院 ---
    "生命科學系": {
        "req": {"自然": 13, "英文": 12}, 
        "desc": "探索生命的奧秘，分生演化。", 
        "compulsory": ["c23", "c21", "c22"] # 普生, 普化, 有機
    },
    "生物科技與產業科學系": {
        "req": {"自然": 13}, 
        "desc": "生技產業的搖籃，產學結合。", 
        "compulsory": ["c23", "c21", "c27"] # 普生, 普化, 統計(生統)
    },

    # --- 社會科學院 ---
    "法律學系": {
        "req": {"國文": 14, "社會": 14, "英文": 13}, 
        "desc": "邏輯清晰，背法條，國考之路。", 
        "compulsory": ["c30", "c31", "c4"] # 法學緒論, 憲法, 英文
    },
    "政治學系": {
        "req": {"社會": 13, "國文": 12}, 
        "desc": "關心公共事務，權力分析。", 
        "compulsory": ["c30", "c33", "c32"] # 法緒, 國際關係, 社會學
    },
    "經濟學系": {
        "req": {"數學": 13, "社會": 12}, 
        "desc": "社會科學裡的數學系。", 
        "compulsory": ["c1", "c8", "c27", "c35"] # 微積分, 經濟, 統計, 投資
    },
    "心理學系": {
        "req": {"自然": 12, "英文": 12, "社會": 12}, 
        "desc": "理組與文組的交會點，心智科學。", 
        "compulsory": ["c7", "c23", "c27"] # 心理學, 普生, 統計
    }
}

DEFAULT_COMPULSORY = ["c4", "c5", "c6"]

# 打工資料庫
JOBS = {
    # 基礎體力活
    "飲料店": {"loc": "育樂街", "pay": 183, "req": {"體能": 5}, "energy": 25, "desc": "搖飲料，手很酸 (體能Lv.5)"},
    "發傳單": {"loc": "台南車站", "pay": 190, "req": {"體能": 8}, "energy": 30, "desc": "站著發補習班傳單 (體能Lv.8)"},
    
    # 專業技能類
    "英文家教": {"loc": "宿舍", "pay": 500, "req": {"語言": 12}, "energy": 20, "desc": "教國中生英文 (語言Lv.12)"},
    "數學家教": {"loc": "宿舍", "pay": 550, "req": {"數學": 12}, "energy": 25, "desc": "教高中生數學 (數學Lv.12)"},
    "程式家教": {"loc": "宿舍", "pay": 600, "req": {"程式": 10}, "energy": 25, "desc": "教大一Python (程式Lv.10)"},
    
    # 校內工讀
    "實驗室工讀": {"loc": "學校", "pay": 200, "req": {"物理": 10}, "energy": 15, "desc": "洗燒杯倒垃圾 (物理Lv.10)"},
    "圖書館上架": {"loc": "圖書館", "pay": 183, "req": {"人文": 5}, "energy": 10, "desc": "享受安靜的整理書本 (人文Lv.5)"},
    
    # 高階實習
    "南科實習": {"loc": "台南車站", "pay": 1000, "req": {"程式": 15, "英文": 12}, "energy": 50, "desc": "去台積電當爆肝實習生 (需搭火車去, 程式Lv.15)"},
    
    # 特殊
    "UberEats": {"loc": "育樂街", "pay": 300, "req": {"體能": 10}, "energy": 40, "desc": "跑外送，需要機車 (需機車, 體能Lv.10)"}
}
ALL_COURSES = [
    # --- 星期一 (Mon) ---
    # 08:00 ~ 11:00 (早八精華時段)
    {"id": "c1", "name": "微積分(一)", "credit": 3, "time": (1, 8), "difficulty": 4, "prof": "王大刀", "desc": "【硬課】全校理組/商管必修，早八惡夢"},
    {"id": "c26", "name": "初級會計學", "credit": 3, "time": (1, 8), "difficulty": 3, "prof": "算盤姨", "desc": "【繁瑣】會計/企管必修，數字要對"},
    {"id": "c36", "name": "台灣歷史與文化", "credit": 2, "time": (1, 10), "difficulty": 2, "prof": "連橫", "desc": "【普通】文學院必修，聽故事"},

    # 13:00 ~ 16:00 (下午第一堂)
    {"id": "c17", "name": "熱力學", "credit": 3, "time": (1, 13), "difficulty": 5, "prof": "焦耳", "desc": "【天書】化工/機械必修，能量守恆"},
    {"id": "c35", "name": "投資學", "credit": 3, "time": (1, 13), "difficulty": 4, "prof": "索羅斯", "desc": "【硬課】經濟系必修，技術分析"},
    {"id": "c7", "name": "心理學導論", "credit": 2, "time": (1, 14), "difficulty": 2, "prof": "佛洛伊", "desc": "【熱門】心理系必修，通識好課"},
    {"id": "c46", "name": "籃球初級", "credit": 0, "time": (1, 15), "difficulty": 1, "prof": "柯比", "desc": "【爽課】流汗舒壓，人超多"},

    # --- 星期二 (Tue) ---
    # 08:00 ~ 11:00
    {"id": "c2", "name": "普通物理", "credit": 3, "time": (2, 8), "difficulty": 3, "prof": "李力學", "desc": "【普通】理工科必修，高中物理延伸"},
    {"id": "c22", "name": "有機化學", "credit": 3, "time": (2, 8), "difficulty": 5, "prof": "諾貝爾", "desc": "【大刀】化學/生科必修，反應機構"},
    {"id": "c37", "name": "西洋文學概論", "credit": 3, "time": (2, 9), "difficulty": 3, "prof": "莎翁", "desc": "【閱讀】外文/歷史必修，讀本很厚"},

    # 13:00 ~ 16:00
    {"id": "c12", "name": "離散數學", "credit": 3, "time": (2, 13), "difficulty": 3, "prof": "圖靈", "desc": "【普通】資工系必修，邏輯集合論"},
    {"id": "c23", "name": "普通生物學", "credit": 3, "time": (2, 13), "difficulty": 3, "prof": "達爾文", "desc": "【記憶】生科/心理必修，背誦量大"},
    {"id": "c27", "name": "統計學", "credit": 3, "time": (2, 14), "difficulty": 4, "prof": "貝氏", "desc": "【偏硬】商管/社科必修，必備工具"},
    {"id": "c32", "name": "社會學導論", "credit": 2, "time": (2, 15), "difficulty": 2, "prof": "韋伯", "desc": "【思考】政治/法律必修，社會觀察"},
    {"id": "c6", "name": "羽球初級", "credit": 0, "time": (2, 15), "difficulty": 1, "prof": "戴教練", "desc": "【爽課】女生最愛，手快有手慢無"},

    # --- 星期三 (Wed) ---
    # 08:00 ~ 11:00
    {"id": "c3", "name": "計算機概論", "credit": 3, "time": (3, 8), "difficulty": 3, "prof": "陳代碼", "desc": "【普通】資工/電機/工管必修，Python"},
    {"id": "c38", "name": "哲學概論", "credit": 2, "time": (3, 10), "difficulty": 3, "prof": "蘇格拉底", "desc": "【燒腦】思考人生，小心睡著"},
    {"id": "c47", "name": "游泳", "credit": 0, "time": (3, 10), "difficulty": 2, "prof": "菲爾普", "desc": "【體能】冬天水冷，夏天消暑"},

    # 13:00 ~ 16:00
    {"id": "c13", "name": "電路學", "credit": 3, "time": (3, 13), "difficulty": 4, "prof": "歐姆", "desc": "【偏硬】電機/光電必修，電子學前哨"},
    {"id": "c21", "name": "普通化學", "credit": 3, "time": (3, 13), "difficulty": 3, "prof": "門得列", "desc": "【基礎】化工/材料/生科必修"},
    {"id": "c34", "name": "管理學", "credit": 3, "time": (3, 13), "difficulty": 2, "prof": "杜拉克", "desc": "【理論】企管/工資管必修，理論多"},
    {"id": "c33", "name": "國際關係", "credit": 2, "time": (3, 15), "difficulty": 2, "prof": "季辛吉", "desc": "【時事】政治系必修，看國際新聞"},
    {"id": "c50", "name": "服務學習", "credit": 0, "time": (3, 15), "difficulty": 1, "prof": "志工隊", "desc": "【必修】週三下午去掃地，0學分"},

    # --- 星期四 (Thu) ---
    # 08:00 ~ 11:00
    {"id": "c9", "name": "工程數學", "credit": 3, "time": (4, 8), "difficulty": 5, "prof": "殺手傑", "desc": "【大魔王】工學院必修，二一關鍵"},
    {"id": "c29", "name": "財務管理", "credit": 3, "time": (4, 9), "difficulty": 4, "prof": "巴菲特", "desc": "【硬課】財管/會計必修，計算繁瑣"},
    {"id": "c44", "name": "現代小說選讀", "credit": 2, "time": (4, 10), "difficulty": 2, "prof": "張愛玲", "desc": "【閱讀】中文/台文必修，文青課"},
    {"id": "c48", "name": "網球初級", "credit": 0, "time": (4, 10), "difficulty": 2, "prof": "費德勒", "desc": "【技巧】撿球撿到死，姿勢要帥"},

    # 13:00 ~ 16:00
    {"id": "c14", "name": "電子學", "credit": 3, "time": (4, 13), "difficulty": 5, "prof": "蕭特基", "desc": "【極硬】電機必修，當人率高"},
    {"id": "c8", "name": "經濟學原理", "credit": 3, "time": (4, 13), "difficulty": 3, "prof": "亞當斯", "desc": "【基礎】商管/社科必修，供需曲線"},
    {"id": "c19", "name": "材料科學導論", "credit": 3, "time": (4, 13), "difficulty": 3, "prof": "張晶格", "desc": "【普通】材料系必修，背結構"},
    {"id": "c4", "name": "大一英文", "credit": 2, "time": (4, 15), "difficulty": 1, "prof": "Mary", "desc": "【大甜課】全校必修，輕鬆拿分"},
    {"id": "c39", "name": "邏輯思考", "credit": 2, "time": (4, 15), "difficulty": 3, "prof": "亞里斯", "desc": "【燒腦】哲學必修，邏輯推演"},

    # --- 星期五 (Fri) ---
    # 08:00 ~ 11:00
    {"id": "c11", "name": "線性代數", "credit": 3, "time": (5, 8), "difficulty": 4, "prof": "高斯", "desc": "【硬課】資工/數學/統計必修，矩陣"},
    {"id": "c20", "name": "邏輯設計", "credit": 3, "time": (5, 8), "difficulty": 3, "prof": "布林", "desc": "【基礎】電機/資工選修，0與1"},
    {"id": "c43", "name": "德文(一)", "credit": 3, "time": (5, 9), "difficulty": 3, "prof": "歌德", "desc": "【偏難】外文系必修，動詞變位"},
    {"id": "c40", "name": "藝術鑑賞", "credit": 2, "time": (5, 10), "difficulty": 1, "prof": "畢卡索", "desc": "【甜課】建築/工設必修，看展覽"},
    {"id": "c10", "name": "重量訓練", "credit": 0, "time": (5, 10), "difficulty": 2, "prof": "館長", "desc": "【實作】健身房，練肌肉"},

    # 13:00 ~ 16:00
    {"id": "c15", "name": "資料結構", "credit": 3, "time": (5, 13), "difficulty": 4, "prof": "林把", "desc": "【硬課】資工必修，程式底子要好"},
    {"id": "c16", "name": "工程力學", "credit": 3, "time": (5, 13), "difficulty": 4, "prof": "牛頓", "desc": "【硬課】土木/機械/航太必修，力學"},
    {"id": "c18", "name": "流體力學", "credit": 3, "time": (5, 13), "difficulty": 5, "prof": "白努利", "desc": "【極硬】水利/航太必修，數學極難"},
    {"id": "c24", "name": "量子物理導論", "credit": 3, "time": (5, 13), "difficulty": 5, "prof": "薛丁格", "desc": "【玄學】物理系必修，波粒二象性"},
    {"id": "c30", "name": "法學緒論", "credit": 2, "time": (5, 13), "difficulty": 2, "prof": "包青天", "desc": "【普通】法律/政治必修，背法條"},
    {"id": "c5", "name": "國文：古典詩詞", "credit": 2, "time": (5, 15), "difficulty": 2, "prof": "老夫子", "desc": "【偏甜】全校必修，賞析與寫作"},
    
    # --- 週末 (Sat/Sun) ---
    # 空白！給玩家自由！
    {"id": "c31", "name": "憲法與人權", "credit": 2, "time": (1, 15), "difficulty": 1, "prof": "孫文", "desc": "【營養】補學分用，移到週一"}, # 移到週一湊數
    {"id": "c45", "name": "簡報技巧與表達", "credit": 2, "time": (5, 10), "difficulty": 2, "prof": "賈伯斯", "desc": "【實用】通識，練口條"},
    {"id": "c49", "name": "瑜珈", "credit": 0, "time": (5, 15), "difficulty": 1, "prof": "印度大師", "desc": "【放鬆】體育選修，拉筋"},
    {"id": "c41", "name": "音樂鑑賞", "credit": 2, "time": (6, 10), "difficulty": 1, "prof": "貝多芬", "desc": "【休閒】週六早上唯一的選修通識"}, # 保留一個給想修的人，但不是必修
    {"id": "c42", "name": "日文(一)", "credit": 3, "time": (6, 13), "difficulty": 2, "prof": "桃太郎", "desc": "【進修】推廣教育中心，週六選修"},
    {"id": "c25", "name": "天文學概論", "credit": 2, "time": (5, 16), "difficulty": 1, "prof": "伽利略", "desc": "【甜課】通識，週五晚上看星星"}
]
# ==========================================
# 2. 輔助函數與核心邏輯
# ==========================================

def get_skill_from_course(course_name):
    name = course_name
    if "微積分" in name or "數學" in name or "統計" in name: return "數學"
    if "程式" in name or "資料結構" in name or "計算機" in name: return "程式"
    if "物理" in name or "力學" in name or "電路" in name or "電子" in name: return "物理"
    if "化學" in name or "材料" in name: return "化學"
    if "英文" in name or "外語" in name or "德文" in name or "日文" in name: return "語言"
    if "國文" in name or "文學" in name or "歷史" in name or "哲學" in name: return "人文"
    if "體育" in name or "球" in name or "游泳" in name or "瑜珈" in name or "重量" in name: return "體能"
    if "心理" in name or "社會" in name or "法" in name or "經濟" in name: return "社會科學"
    if "管理" in name or "行銷" in name or "投資" in name or "財" in name: return "商管"
    if "設計" in name or "藝術" in name or "音樂" in name or "簡報" in name: return "藝術與表達"
    return "通用知識"

def get_chinese_weekday(dt):
    weekdays = ["一", "二", "三", "四", "五", "六", "日"]
    return weekdays[dt.weekday()]

def init_game():
    if 'game_phase' not in st.session_state:
        st.session_state.game_phase = 'create_character'
        st.session_state.game_time = START_DATE
        st.session_state.player_name = "同學"
        st.session_state.gender = "其他"
        # 初始變數
        st.session_state.hs_stats = {"國文": 10, "英文": 10, "數學": 10, "自然": 10, "社會": 10}
        st.session_state.skills = {} 
        
        st.session_state.major = ""
        st.session_state.schedule = []
        st.session_state.course_mastery = {}
        st.session_state.exam_results = {}
        
        st.session_state.energy = 100
        st.session_state.max_energy = 100
        st.session_state.money = 8500
        st.session_state.location = "宿舍"
        st.session_state.owned_vehicles = ["走路"]
        st.session_state.current_transport = "走路"
        st.session_state.inventory = {}
        st.session_state.log = []
        st.session_state.last_night_exhausted = False
        # --- 【新增】人際關係變數 ---
        # 格式: {"小雅": 0, "凱文": 20} (0~100)
        st.session_state.relationships = {name: 0 for name in NPCS.keys()}
        
        # NPC 目前位置 (動態變化)
        st.session_state.npc_locations = {name: "學校" for name in NPCS.keys()}


init_game()

def add_log(text):
    time_str = st.session_state.game_time.strftime("%m/%d %H:%M")
    st.session_state.log.insert(0, f"[{time_str}] {text}")

def gain_skill_exp(skill_name, exp_amount):
    if skill_name not in st.session_state.skills:
        st.session_state.skills[skill_name] = {"lv": 1, "exp": 0, "max_exp": 100}
    
    skill = st.session_state.skills[skill_name]
    skill["exp"] += exp_amount
    
    while skill["exp"] >= skill["max_exp"]:
        skill["exp"] -= skill["max_exp"]
        skill["lv"] += 1
        st.toast(f"🎉 [{skill_name}] 升到了 Lv.{skill['lv']}！", icon="🆙")
        add_log(f"🆙 [{skill_name}] 升級！Lv.{skill['lv']}")
        
        if skill_name == "體能":
            st.session_state.max_energy += 5
            add_log(f"💪 體力上限增加至 {st.session_state.max_energy}")

def trigger_midterm_exam():
    st.toast("🔥 期中考週開始！系統正在改考卷...", icon="📝")
    add_log("【系統】============ 期中考成績單 ============")
    
    total_score = 0
    total_credits = 0
    gpa_points = 0
    
    for cid in st.session_state.schedule:
        # 1. 取得課程資料
        c = next((x for x in ALL_COURSES if x["id"] == cid), None)
        if not c: continue
        
        # 2. 讀取數據
        mastery = st.session_state.course_mastery.get(cid, 0)
        difficulty = c.get("difficulty", 3) # 預設難度 3
        
        # 3. 取得對應技能等級
        skill_type = get_skill_from_course(c["name"])
        # 防呆：如果技能字典裡沒有這個技能，預設 Lv.1
        skill_data = st.session_state.skills.get(skill_type, {"lv": 1})
        skill_lv = skill_data["lv"]
        
        # --- 4. 分數計算核心公式 ---
        
        # A. 基礎分：難度越高，基礎分越低 (甜課70起跳，地獄課30起跳)
        # Diff 1(70), Diff 2(60), Diff 3(50), Diff 4(40), Diff 5(30)
        base_score = 80 - (difficulty * 10)
        
        # B. 熟練度加成：最高拿 40 分 (熟練度100時)
        mastery_bonus = mastery * 0.4
        
        # C. 技能加成：等級 x 2 (Lv.10 +20分, Lv.20 +40分)
        skill_bonus = skill_lv * 2
        
        # D. 運氣浮動
        luck = random.randint(-5, 8)
        
        # 總分計算
        final_score = base_score + mastery_bonus + skill_bonus + luck
        
        # 限制分數在 0 ~ 100 之間
        final_score = int(min(100, max(0, final_score)))
        
        # 5. 存檔與記錄
        st.session_state.exam_results[cid] = final_score
        
        # 判斷及格
        status = "✅ PASS" if final_score >= 60 else "❌ 被當"
        prof_comment = ""
        if final_score < 40: prof_comment = "(教授搖頭)"
        elif final_score >= 90: prof_comment = "(卷哥卷姐!)"
        
        add_log(f"{c['name']}: {final_score}分 {status} {prof_comment}")
        
        # 6. 計算 GPA 權重
        credit = c['credit'] if c['credit'] > 0 else 0 # 體育課不算GPA
        if credit > 0:
            total_credits += credit
            # 簡單GPA換算 (4.0制)
            if final_score >= 80: gp = 4.0
            elif final_score >= 70: gp = 3.0
            elif final_score >= 60: gp = 2.0
            elif final_score >= 50: gp = 1.0
            else: gp = 0
            gpa_points += (gp * credit)
            
    # 7. 學期總結 (修正縮排位置)
    if total_credits > 0:
        semester_gpa = round(gpa_points / total_credits, 2)
        add_log(f"📊 本學期 GPA: {semester_gpa}")
        if semester_gpa < 2.0:
            add_log("⚠️ 警告：你的成績有點危險，可能會被二一！")
        elif semester_gpa >= 4.0:
            st.session_state.money += 5000
            add_log("🏆 獲得書卷獎！學校發放獎學金 $5000")
            st.toast("獲得書卷獎獎學金！")
            
    add_log("==========================================")

def pass_time(minutes, attended_cid=None):
    """
    minutes: 經過的分鐘數
    attended_cid: 如果是因為「上課」而消耗時間，傳入該課程ID，否則為 None
    """
    old_time = st.session_state.game_time
    new_time = old_time + timedelta(minutes=minutes)
    st.session_state.game_time = new_time
    current_hour = new_time.hour
    for name, data in NPCS.items():
        schedule = data["location_schedule"]
        # 找到最近的時間點
        # 例如現在 13點，最近的時間點是 12點 -> 去育樂街
        sorted_hours = sorted(schedule.keys())
        target_loc = "宿舍" # 預設半夜
        for h in sorted_hours:
            if current_hour >= h:
                target_loc = schedule[h]
        
        st.session_state.npc_locations[name] = target_loc
    # --- 1. 自動檢查翹課 (Auto-Skip Check) ---
    # 邏輯：如果這段時間內有一堂課開始了，但你沒有在「上」它，就算翹課。
    
    # 取得今天是星期幾 (1-7)
    wd = old_time.isoweekday()
    
    for cid in st.session_state.schedule:
        # 如果這就是我們正在上的課，那就沒問題，跳過檢查
        if cid == attended_cid:
            continue
            
        c = next((x for x in ALL_COURSES if x["id"] == cid), None)
        if not c: continue
        
        # 檢查課程時間是否在「原本時間」與「新時間」之間
        # 課程時間：週 c['time'][0], c['time'][1]點
        if c['time'][0] == wd:
            class_start_hour = c['time'][1]
            
            # 判斷時間重疊：如果 [old_time_hour, new_time_hour] 涵蓋了 課程開始時間
            # 簡單判斷：如果現在的小時 <= 課程開始 < 未來的小時
            # (這裡做簡化判斷，假設跨日不會同時有課)
            if old_time.hour <= class_start_hour < new_time.hour:
                # 抓到了！這堂課開始了，但你在做別的事
                
                # --- 觸發點名檢定 ---
                st.toast(f"你正在翹掉 {c['name']}...", icon="🙈")
                
                # 點名機率 (40% + 運氣修正)
                # 簡單版：固定 40%
                prob = 0.4
                if random.random() < prob:
                    penalty = 20
                    # 確保字典存在
                    if 'course_mastery' not in st.session_state: st.session_state.course_mastery = {}
                    if cid not in st.session_state.course_mastery: st.session_state.course_mastery[cid] = 0
                    
                    st.session_state.course_mastery[cid] -= penalty
                    add_log(f"💀 【點名】{c['name']} 沒到被抓包！熟練度 -{penalty}")
                    st.error(f"慘了！{c['name']} 教授點名，你不在！")
                else:
                    add_log(f"🙈 翹掉了 {c['name']}，幸好沒點名。")

    # --- 2. 日期與其他變更 ---
    if new_time.date() > old_time.date():
        add_log("--- 日期變更 ---")

    if new_time.month != old_time.month:
        st.session_state.money += 8500
        add_log("💰 月初入帳：生活費 $8500")

    if old_time < MIDTERM_START and new_time >= MIDTERM_START:
        trigger_midterm_exam()
        
    if minutes >= 60:
        # 基礎機率 15%
        if random.random() < 0.15:
            trigger_random_event()
            
    if new_time.hour >= 2 and new_time.hour < 6:
        st.error("太晚了！累倒在路邊...")
        st.session_state.last_night_exhausted = True
        sleep_action()

def trigger_random_event():
    events = [
        {
            "msg": "🚲 慘！你的腳踏車被拖吊了！去領車花了 $100。",
            "effect": lambda: update_state(money=-100),
            "cond": lambda: "腳踏車" in st.session_state.owned_vehicles
        },
        {
            "msg": "🌧️ 突然下起午後雷陣雨！全身濕透，心情變差，體力 -10。",
            "effect": lambda: update_state(energy=-10),
            "cond": lambda: st.session_state.location not in ["宿舍"] # 在室外才會淋雨
        },
        {
            "msg": "🍀 走在勝利路撿到一張百鈔！小確幸 +$100。",
            "effect": lambda: update_state(money=100),
            "cond": lambda: True
        },
        {
            "msg": "🍜 突然好想喝牛肉湯... 忍不住去吃了一碗 ($-150, 體力+30)",
            "effect": lambda: update_state(money=-150, energy=30),
            "cond": lambda: st.session_state.money >= 150
        },
        {
            "msg": "💻 筆電突然藍屏死機！重灌花了好久時間... (時間流逝 2hr)",
            "effect": lambda: pass_time(120), # 這裡可能會遞迴呼叫，小心使用，建議只扣數值
            "cond": lambda: True
        },
        {
            "msg": "📢 遇到社團博覽會，被熱情的學長姐拉去聽解說 (社會科學經驗 +20)",
            "effect": lambda: gain_skill_exp("社會科學", 20),
            "cond": lambda: st.session_state.location == "學校"
        }
    ]
    
    # 篩選符合條件的事件
    valid_events = [e for e in events if e["cond"]()]
    
    if valid_events:
        event = random.choice(valid_events)
        st.toast(event["msg"], icon="⚡")
        add_log(f"⚡ {event['msg']}")
        # 執行效果
        event["effect"]()

# 輔助更新狀態的小工具
def update_state(money=0, energy=0):
    st.session_state.money += money
    st.session_state.energy = min(st.session_state.max_energy, st.session_state.energy + energy)
    
def sleep_action():
    now = st.session_state.game_time
    target = now.replace(hour=8, minute=0, second=0)
    if target <= now: target += timedelta(days=1)
    
    st.session_state.game_time = target
    
    phy_lv = st.session_state.skills.get("體能", {}).get("lv", 10)
    st.session_state.max_energy = 100 + (phy_lv * 5)
    
    rec = 0.5 if st.session_state.last_night_exhausted else 1.0
    st.session_state.energy = int(st.session_state.max_energy * rec)
    st.session_state.last_night_exhausted = False
    
    add_log(f"睡醒了，體力 {st.session_state.energy}/{st.session_state.max_energy}")
    st.rerun()

def calculate_travel_time(start, end, transport):
    base_time = LOCATIONS.get(start, {}).get(end, 20)
    speed = VEHICLES_CONFIG[transport]["speed"]
    if start in ["宿舍", "學校"] and end in ["宿舍", "學校"] and transport == "機車": return -1
    return max(5, int(base_time / speed))

def get_current_course():
    now = st.session_state.game_time
    wd = now.isoweekday()
    hr = now.hour
    for cid in st.session_state.schedule:
        c = next((x for x in ALL_COURSES if x["id"]==cid), None)
        if c:
            dur = c['credit'] if c['credit']>0 else 2
            if c['time'][0]==wd and (c['time'][1] <= hr < c['time'][1]+dur):
                return c
    return None

# ==========================================
# 3. 介面 (UI)
# ==========================================
st.set_page_config(page_title="成大生存 RPG v3.5", layout="wide")

# --- 階段 1: 創角 ---
if st.session_state.game_phase == 'create_character':
    st.title("📝 新生報到：填寫資料")
    st.info("歡迎來到成功大學！在開始你的大學生活前，請先填寫學籍資料。")
    
    # 使用兩欄排版：左邊填個資，右邊填成績
    col_info, col_stats = st.columns([1, 1.5])
    
    with col_info:
        st.subheader("👤 基本資料")
        # 輸入名字
        name_input = st.text_input("你的名字", value="王小明", max_chars=10)
        # 選擇性別
        gender_input = st.radio("生理性別", ["男", "女", "其他"], horizontal=True, help="這可能會影響某些宿舍事件或NPC的對話。")
        
        st.write("---")
        st.caption(f"你好，{name_input} 同學！\n準備好迎接你的大學生活了嗎？")

    with col_stats:
        st.subheader("🧠 學測成績 (初始技能)")
        st.write("這將決定你大一開局的「技能等級」。")
        
        points = 10
        c1, c2 = st.columns(2)
        with c1:
            chi = st.slider("國文", 10, 15, 10)
            eng = st.slider("英文", 10, 15, 10)
            mat = st.slider("數學", 10, 15, 10)
        with c2:
            sci = st.slider("自然", 10, 15, 10)
            soc = st.slider("社會", 10, 15, 10)
            
        used = (chi-10)+(eng-10)+(mat-10)+(sci-10)+(soc-10)
        remain = points - used
        
        if remain > 0:
            st.warning(f"⚠️ 你還有 {remain} 點數沒用完！")
        elif remain < 0:
            st.error(f"🚫 點數超標 ({remain})！請調整數值。")
        else:
            st.success("✅ 點數分配完美！")
    
    st.divider()
    
    if remain == 0:
        if st.button("確認資料，送出入學申請", type="primary", use_container_width=True):
            # 儲存資料
            st.session_state.player_name = name_input
            st.session_state.gender = gender_input
            st.session_state.hs_stats = {"國文":chi, "英文":eng, "數學":mat, "自然":sci, "社會":soc}
            
            st.toast(f"歡迎加入成大，{name_input}！")
            st.session_state.game_phase = 'select_major'
            st.rerun()
# --- 階段 2: 選系 ---
elif st.session_state.game_phase == 'select_major':
    st.title("🎓 申請入學")
    s = st.session_state.hs_stats
    st.info(f"高中成績：國{s['國文']} 英{s['英文']} 數{s['數學']} 自{s['自然']} 社{s['社會']}")
    avail = []
    for m, d in NCKU_MAJORS.items():
        if all(s[k] >= v for k, v in d["req"].items()):
            avail.append(m)
            st.success(f"✅ {m}")
        else:
            st.caption(f"🔒 {m} - 分數不足")
    if avail:
        sel = st.selectbox("選擇志願", avail)
        if st.button("確認註冊"):
            st.session_state.major = sel
            st.session_state.game_phase = 'select_major_process' # 避免重複執行
            major_data = NCKU_MAJORS.get(sel, {})
            compulsory_courses = major_data.get("compulsory", DEFAULT_COMPULSORY)
            st.session_state.schedule = list(compulsory_courses)
            st.session_state.game_phase = 'course_selection'
            st.rerun()
    else: st.error("沒學校念，請重整")

# --- 階段 3: 選課 ---
elif st.session_state.game_phase == 'course_selection':
    st.title("📅 課表安排")
    st.info("請在左側勾選課程，右側會即時顯示課表預覽。")
    # 取得目前科系的必修課列表
    major_data = NCKU_MAJORS.get(st.session_state.major, {})
    compulsory_ids = major_data.get("compulsory", DEFAULT_COMPULSORY)
    
    st.info(f"你是 **{st.session_state.major}** 的新生，系上已幫你安排了 **{len(compulsory_ids)} 門必修課** (已鎖定)。\n請再自由選擇其他選修課。")
    col_select, col_preview = st.columns([1, 1])
    elective_ids = []

    with col_select:
        st.subheader("📖 課程清單")
        tabs = st.tabs(["週一", "週二", "週三", "週四", "週五", "週六"])
        for day_idx, tab in enumerate(tabs, 1):
            with tab:
                day_courses = [c for c in ALL_COURSES if c['time'][0] == day_idx]
                if not day_courses: st.caption("本日無課程")
                
                for c in day_courses:
                    is_compulsory = c['id'] in compulsory_ids
                    is_checked = is_compulsory or (c['id'] in st.session_state.schedule)
                    
                    chk = st.checkbox(
                        f"{c['name']} ({c['time'][1]}:00) [{c['credit']}學分] {'🔴必修' if is_compulsory else ''}", 
                        value=is_checked, 
                        key=f"chk_{c['id']}", 
                        disabled=is_compulsory,
                        help=f"👨‍🏫 {c.get('prof','?')}\n🔥 硬度：{'⭐'*c.get('difficulty',3)}\n💬 {c['desc']}"
                    )
                    
                    if chk and not is_compulsory:
                        elective_ids.append(c['id'])

    final_schedule = list(set(compulsory_ids + elective_ids))

    with col_preview:
        st.subheader("👀 課表預覽")
        schedule_grid = {d: {} for d in range(1, 7)}
        conflict = False
        
        for cid in final_schedule:
            c = next((course for course in ALL_COURSES if course["id"] == cid), None)
            if not c: continue # 防呆

            d, h = c["time"]
            duration = c['credit'] if c['credit'] > 0 else 2
            
            display_name = c["name"]
            if cid in compulsory_ids:
                display_name = f"🔴{c['name']}"
            
            for i in range(duration):
                current_h = h + i
                if current_h in schedule_grid[d]:
                    st.error(f"❌ 衝堂：週{d} {current_h}:00")
                    conflict = True
                if i == 0: schedule_grid[d][current_h] = display_name
                else: schedule_grid[d][current_h] = "  ↳"

        cols = st.columns(7)
        for i, d in enumerate(["", "一", "二", "三", "四", "五", "六"]): cols[i].write(f"**{d}**")
        for h in range(8, 20):
            cols = st.columns(7)
            cols[0].caption(f"{h}:00")
            for d in range(1, 7):
                cname = schedule_grid[d].get(h, "")
                if cname == "  ↳": cols[d].caption("  |")
                elif cname: cols[d].info(cname)
                else: cols[d].write(".")

        total_credit = sum(next((c['credit'] for c in ALL_COURSES if c['id'] == cid), 0) for cid in final_schedule)
        st.write(f"總學分：{total_credit}")

        if st.button("選課完成，開始大學生活！", type="primary", disabled=conflict):
            if len(final_schedule) == 0: st.warning("至少選一堂課吧，不然會被退學的！")
            else:
                # 1. 儲存課表
                st.session_state.schedule = final_schedule
                
                # 2. 初始化技能 (原本的代碼)
                hs = st.session_state.hs_stats
                st.session_state.skills = {
                    "數學": {"lv": hs["數學"], "exp": 0, "max_exp": 100},
                    "語言": {"lv": hs["英文"], "exp": 0, "max_exp": 100},
                    "物理": {"lv": hs["自然"], "exp": 0, "max_exp": 100},
                    "化學": {"lv": hs["自然"], "exp": 0, "max_exp": 100},
                    "人文": {"lv": hs["國文"], "exp": 0, "max_exp": 100},
                    "社會科學": {"lv": hs["社會"], "exp": 0, "max_exp": 100},
                    "體能": {"lv": hs["自然"], "exp": 0, "max_exp": 100},
                    "程式": {"lv": 1, "exp": 0, "max_exp": 100},
                    "藝術與表達": {"lv": 5, "exp": 0, "max_exp": 100},
                    "商管": {"lv": 1, "exp": 0, "max_exp": 100}
                }
                
                # 3. 初始化其他狀態
                if 'course_mastery' not in st.session_state: st.session_state.course_mastery = {}
                for cid in final_schedule: st.session_state.course_mastery[cid] = 0
                
                st.session_state.max_energy = 100 + (st.session_state.skills["體能"]["lv"] * 5)
                st.session_state.energy = st.session_state.max_energy
                
                # --- 【新增】 4. 寫入開場劇情 (Story) ---
                name = st.session_state.player_name
                major = st.session_state.major
                
                # 清空 Log，確保第一條是劇情
                st.session_state.log = []
                
                story_text = (
                    f"【劇情】{name} 拖著沉重的行李箱，站在成大光復校區的門口。"
                    f"南部的太陽毫不留情地曝曬著，你擦了擦汗，看著手裡的學生證——"
                    f"「{major}」。這就是未來四年要奮鬥的地方嗎？"
                    f"你看著周圍熙熙攘攘的學生，深吸一口氣，邁出了第一步..."
                )
                add_log(story_text)
                st.toast("🎉 歡迎來到成大！遊戲開始！", icon="🎓")
                # -------------------------------------

                st.session_state.game_phase = 'main_game'
                st.rerun()

# --- 階段 4: 主遊戲 ---
elif st.session_state.game_phase == 'main_game':
    if 'skills' not in st.session_state: st.session_state.skills = {}
    if 'inventory' not in st.session_state: st.session_state.inventory = {}
    if 'course_mastery' not in st.session_state: st.session_state.course_mastery = {}
    if 'exam_results' not in st.session_state: st.session_state.exam_results = {}

    with st.sidebar:
        st.title(f"👤 {st.session_state.player_name}")
        st.caption(f"{st.session_state.major} / {st.session_state.gender}")
        now = st.session_state.game_time
        st.metric("📆 日期", f"{now.month}/{now.day} ({get_chinese_weekday(now)}) {now.hour}:{now.minute:02d}")
        st.metric("❤️ 體力", f"{st.session_state.energy}/{st.session_state.max_energy}")
        st.metric("💰 存款", f"${st.session_state.money}")
        
        st.divider()
        st.subheader("🎒 技能")
        for s_name, s_data in st.session_state.skills.items():
            if s_data["lv"] > 1 or s_data["exp"] > 0:
                st.write(f"**{s_name} Lv.{s_data['lv']}**")
                st.progress(s_data["exp"] / 100)

        st.divider()
        st.subheader("🎒 背包")
        for item, cnt in st.session_state.inventory.items():
            if cnt > 0:
                c1, c2 = st.columns([2,1])
                c1.write(f"{item} x{cnt}")
                if c2.button("用", key=f"use_{item}"):
                    eff = ITEMS[item]
                    if eff["effect"]=="energy":
                        st.session_state.energy = min(st.session_state.max_energy, st.session_state.energy + eff["val"])
                    st.session_state.inventory[item]-=1
                    if st.session_state.inventory[item] <= 0: del st.session_state.inventory[item]
                    st.rerun()

    t1, t2, t3, t4, t5, t6, t7 = st.tabs(["🏃 行動", "👥 社交", "🏪 商店", "💼 打工", "🎪 社團", "📅 課表", "🗺️ 移動"])
    
    with t1:
        st.header(f"📍 {st.session_state.location}")
        
        with st.expander("📅 快速查看課表"):
            for cid in st.session_state.schedule:
                c = next((x for x in ALL_COURSES if x["id"]==cid), None)
                if c:
                    st.caption(f"週{c['time'][0]} {c['time'][1]}:00 - {c['name']}")

        cur = get_current_course()
        if cur:
            dur = cur['credit'] if cur['credit']>0 else 2
            st.info(f"🔔 上課鐘響！**{cur['name']}** ({dur}hr)")
            
            c_attend, c_skip = st.columns(2)
            
            with c_attend:
                if st.session_state.location == "學校":
                    with st.expander("🏫 進教室", expanded=True):
                        att = st.radio("態度", ["🔥 認真", "📱 滑手機", "😴 補眠"], key="att_radio")
                        if st.button("執行"):
                            if att == "🔥 認真":
                                diff = cur.get('difficulty', 3)
                                base_cost_per_hr = 4 + (diff * 2) 
                                cost = base_cost_per_hr * dur
                                
                                if st.session_state.energy >= cost:
                                    st.session_state.energy -= cost
                                    pass_time(dur*60, attended_cid=cur['id'])
                                    
                                    base_xp_per_hr = 5 + (diff * 10)
                                    total_xp = base_xp_per_hr * dur
                                    ts = get_skill_from_course(cur['name'])
                                    gain_skill_exp(ts, total_xp)
                                    st.session_state.course_mastery[cur['id']] += 10
                                    add_log(f"認真上課，{ts}經驗+{total_xp}")
                                    st.rerun()
                                else: st.error("體力不足")
                                
                            elif att == "📱 滑手機":
                                st.session_state.energy -= 2*dur
                                pass_time(dur*60)
                                ts = get_skill_from_course(cur['name'])
                                gain_skill_exp(ts, 5*dur)
                                if random.random()<0.3:
                                    st.session_state.course_mastery[cur['id']] -= 5
                                    add_log("滑手機被抓包！")
                                else:
                                    st.session_state.course_mastery[cur['id']] += 2
                                st.rerun()
                                
                            elif att == "😴 補眠":
                                pass_time(dur*60)
                                st.session_state.energy = min(st.session_state.max_energy, st.session_state.energy + 5*dur)
                                if random.random()<0.5:
                                    st.session_state.course_mastery[cur['id']] -= 5
                                    add_log("睡覺被抓包！")
                                st.rerun()
                else:
                    st.warning("不在學校")
                    if st.button("前往學校"):
                        cost = calculate_travel_time(st.session_state.location, "學校", st.session_state.current_transport)
                        if cost!=-1: pass_time(cost); st.session_state.location="學校"; st.rerun()
            with c_skip:
                with st.expander("🕊️ 翹課 / 自由活動", expanded=True):
                    st.write("你可以選擇**不做任何事**，直接去「打工」、「社團」或「宿舍」做別的事。")
                    st.warning("⚠️ 警告：若在這段時間做其他事，將自動視為翹課 (有點名風險)。")
                    
                    st.divider()
                    # 這裡提供一個單純「混時間」的按鈕，給不知道要做什麼的玩家
                    if st.button("找地方混 (回復體力)"):
                        # 這裡沒有傳入 attended_cid，所以 pass_time 會自動觸發翹課判定
                        pass_time(dur*60) 
                        st.session_state.energy = min(st.session_state.max_energy, st.session_state.energy + 15)
                        add_log("找了個沒人的地方發呆，體力恢復。")
                        st.rerun()

        st.divider()
        c1, c2 = st.columns(2)
        if st.session_state.location == "宿舍":
            with c1: 
                if st.button("💤 睡覺"): sleep_action()
            with c2:
                if st.session_state.schedule:
                    subj = st.selectbox("自習", [c["name"] for c in ALL_COURSES if c["id"] in st.session_state.schedule])
                    if st.button("📖 讀書 (-15體力)"):
                        st.session_state.energy -= 15
                        pass_time(120)
                        cid = next(c["id"] for c in ALL_COURSES if c["name"] == subj)
                        st.session_state.course_mastery[cid] += 5
                        sn = get_skill_from_course(subj)
                        gain_skill_exp(sn, 20)
                        add_log(f"自習{subj}，{sn}經驗+20")
                        st.rerun()
        elif st.session_state.location == "育樂街":
            if st.button("🍱 吃飯 (+$30體力, -$100)"):
                if st.session_state.money >= 100:
                    st.session_state.money -= 100
                    st.session_state.energy = min(st.session_state.max_energy, st.session_state.energy+30)
                    pass_time(60); st.rerun()
        elif st.session_state.location == "南紡":
            if st.button("🎬 看電影 (-$400)"):
                if st.session_state.money >= 400:
                    st.session_state.money -= 400
                    pass_time(180)
                    gain_skill_exp("藝術與表達", 10)
                    st.rerun()
            if "機車" not in st.session_state.owned_vehicles:
                if st.button("🛵 買機車 ($50000)"):
                    if st.session_state.money >= 50000:
                        st.session_state.money -= 50000
                        st.session_state.owned_vehicles.append("機車")
                        st.rerun()
    with t2: # 假設這是第二個 tab
        st.header("👥 人際關係")
        
        # 1. 搜尋附近的 NPC
        current_loc = st.session_state.location
        nearby_npcs = [n for n, loc in st.session_state.npc_locations.items() if loc == current_loc]
        
        if nearby_npcs:
            st.success(f"你在 **{current_loc}** 看到了：{'、'.join(nearby_npcs)}")
            
            # 選擇互動對象
            target_npc = st.radio("想找誰搭話？", nearby_npcs, horizontal=True)
            npc_data = NPCS[target_npc]
            relation = st.session_state.relationships[target_npc]
            
            # 顯示好感度與狀態
            col_img, col_act = st.columns([1, 2])
            with col_img:
                st.subheader(target_npc)
                st.caption(npc_data["desc"])
                st.progress(relation / 100, text=f"好感度: {relation}")
                
                # 根據好感度顯示稱號
                status = "陌生人"
                if relation >= 30: status = "朋友"
                if relation >= 60: status = "知己"
                if relation >= 90: status = "戀人 ❤️"
                st.write(f"關係：**{status}**")

            with col_act:
                # 互動按鈕
                with st.expander("💬 聊天 / 搭訕", expanded=True):
                    if st.button("🗣️ 聊天 (耗時 30分)", key=f"chat_{target_npc}"):
                        pass_time(30)
                        # 生成 AI 對話
                        dialogue = generate_npc_dialogue(target_npc, relation)
                        st.info(f"{target_npc}: 「{dialogue}」")
                        
                        # 計算好感增加 (看魅力技能)
                        charm_lv = st.session_state.skills.get("藝術與表達", {"lv":1})["lv"]
                        bonus = random.randint(2, 5) + (charm_lv // 2)
                        st.session_state.relationships[target_npc] = min(100, relation + bonus)
                        add_log(f"跟{target_npc}聊天，好感度+{bonus}")
                        st.rerun()

                with st.expander("🎁 送禮物"):
                    # 列出背包裡的物品
                    if st.session_state.inventory:
                        gift = st.selectbox("選擇禮物", list(st.session_state.inventory.keys()))
                        if st.button("送出禮物"):
                            st.session_state.inventory[gift] -= 1
                            if st.session_state.inventory[gift] <= 0: del st.session_state.inventory[gift]
                            
                            if gift == npc_data["fav_item"]:
                                st.balloons()
                                st.success(f"{target_npc}: 「哇！你怎麼知道我喜歡這個！太開心了！」")
                                st.session_state.relationships[target_npc] = min(100, relation + 15)
                            else:
                                st.write(f"{target_npc}: 「喔...謝謝你。」")
                                st.session_state.relationships[target_npc] = min(100, relation + 3)
                            st.rerun()
                    else:
                        st.caption("背包空空如也，去商店買點東西吧。")

        else:
            st.info(f"現在 **{current_loc}** 沒有熟人。\n去別的地方晃晃，或者等晚點再來？")
            
        st.divider()
        st.caption("📍 全體 NPC 目前位置 (作弊視角)：")
        st.json(st.session_state.npc_locations)
    with t3: # 假設這是商店
        st.header("🏪 成大福利社 / 7-11")
        st.info(f"持有現金: ${st.session_state.money}")
        
        # 使用 Tabs 分類商品
        tab_food, tab_study, tab_life, tab_luxury = st.tabs(["🍱 飲食", "📚 學業", "🧴 生活", "💎 奢侈"])
        
        # 輔助函數：顯示商品列表
        def show_shop_items(category_filter, tab_name):
            cols = st.columns(3)
            filtered_items = {}
            for k, v in ITEMS.items():
                if category_filter(k, v):
                    filtered_items[k] = v
            
            for i, (name, item) in enumerate(filtered_items.items()):
                with cols[i % 3]:
                    with st.expander(f"{name} ${item['price']}"):
                        st.caption(item['desc'])
                        
                        # --- 關鍵修改 ---
                        # 在 key 裡面加上 tab_name，確保唯一性
                        # 例如: "buy_普拿疼_life" 和 "buy_普拿疼_all" 就會被視為不同按鈕
                        unique_key = f"buy_{name}_{tab_name}"
                        # ---------------
                        
                        if st.button("購買", key=unique_key):
                            if name == "機車" and "機車" in st.session_state.owned_vehicles:
                                st.error("你已經有車了")
                            elif st.session_state.money >= item['price']:
                                st.session_state.money -= item['price']
                                if name == "機車":
                                    st.session_state.owned_vehicles.append("機車")
                                else:
                                    st.session_state.inventory[name] = st.session_state.inventory.get(name, 0) + 1
                                st.toast(f"已購買 {name}")
                                st.rerun()
                            else:
                                st.error("現金不足")

        # 呼叫時記得傳入第二個參數 (分頁名稱)
        with tab_food:
            show_shop_items(lambda k, v: v['effect'] == 'energy', "food")
        
        with tab_study:
            show_shop_items(lambda k, v: k in ["原子筆", "筆記本", "歐趴糖", "工程計算機", "原文書"], "study")
            
        with tab_life:
            show_shop_items(lambda k, v: k in ["衛生紙", "雨傘", "腳踏車大鎖", "普拿疼"], "life")
            
        with tab_luxury:
            show_shop_items(lambda k, v: k in ["Switch", "蘋果筆電", "機車"], "luxury")

    with t4:
        loc = st.session_state.location
        jobs = [j for n, j in JOBS.items() if j["loc"]==loc]
        if jobs:
            for name, j in JOBS.items():
                if j["loc"] != loc: continue
                req_text = ", ".join([f"{k} Lv.{v}" for k,v in j["req"].items()])
                qual = all(st.session_state.skills.get(k, {"lv":0})["lv"] >= v for k,v in j["req"].items())
                with st.expander(f"{name} (${j['pay']}/hr)"):
                    st.write(j["desc"])
                    st.caption(f"需: {req_text}")
                    if qual:
                        if st.button(f"打工 (-{j['energy']}體力)", key=name):
                            if st.session_state.energy >= j['energy']:
                                st.session_state.energy -= j['energy']
                                st.session_state.money += j['pay']*2
                                pass_time(120)
                                gain_skill_exp("社會科學", 10)
                                st.rerun()
                            else: st.error("體力不足")
                    else: st.error("資格不符")
        else: st.info("這裡沒打工")

    with t5:
        st.header("🎪 社團")
        if st.session_state.location == "學校":
            cols = st.columns(3)
            for i, (name, club) in enumerate(CLUBS.items()):
                with cols[i%3]:
                    with st.expander(name):
                        st.caption(club["desc"])
                        st.write(f"💪 耗體: {club['energy']}")
                        st.write(f"📈 {club['skill']} +{club['exp']}XP")
                        if st.button("參加", key=f"c_{name}"):
                            if st.session_state.energy >= club['energy']:
                                st.session_state.energy -= club['energy']
                                pass_time(120)
                                gain_skill_exp(club['skill'], club['exp'])
                                st.rerun()
                            else: st.error("體力不足")
        else: st.warning("請先去學校")

    with t6:
        st.subheader("📊 學習狀況")
        for cid in st.session_state.schedule:
            c = next((x for x in ALL_COURSES if x["id"]==cid), None)
            if c:
                mastery = st.session_state.course_mastery.get(cid, 0)
                score = st.session_state.exam_results.get(cid, "未考")
                st.write(f"**{c['name']}**")
                st.progress(min(100, mastery))
                st.caption(f"熟練度: {mastery}/100 | 成績: {score}")

    with t7:
        st.header("🛵 移動")
        cur = st.session_state.location
        trans = st.session_state.current_transport
        for dest in LOCATIONS.get(cur, {}):
            cost = calculate_travel_time(cur, dest, trans)
            if cost != -1:
                if st.button(f"去 {dest} ({cost}分)", key=f"move_{dest}"):
                    pass_time(cost)
                    st.session_state.location = dest
                    st.rerun()