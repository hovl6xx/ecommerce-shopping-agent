"""Generate demo product data without LLM — template-based approach.

Creates ~120 products across 6 categories: 手机/笔记本/耳机/手表/相机/家电
"""
import json
import random
import os

# ── Category definitions ──────────────────────────────────────────
CATEGORIES = {
    "手机": {
        "brands": ["华为", "小米", "OPPO", "vivo", "荣耀", "三星"],
        "models": {
            "华为": ["Mate 60 Pro", "Pura 70 Pro", "Mate 70", "nova 13 Pro", "畅享70 Pro"],
            "小米": ["14 Ultra", "Redmi K70 Pro", "Civi 4 Pro", "MIX Fold 4", "Redmi Note 14 Pro"],
            "OPPO": ["Find X7 Ultra", "Reno12 Pro", "Find N4 Flip", "A3 Pro"],
            "vivo": ["X200 Pro", "S19 Pro", "iQOO Neo9 Pro", "X Fold3 Pro"],
            "荣耀": ["Magic6 Pro", "荣耀200 Pro", "X50 GT", "Magic V3"],
            "三星": ["Galaxy S25 Ultra", "Galaxy Z Flip6", "Galaxy A55"],
        },
        "price_range": (999, 8999),
        "prefix": "phone",
    },
    "笔记本电脑": {
        "brands": ["联想", "华为", "小米", "华硕", "惠普", "Apple"],
        "models": {
            "联想": ["ThinkPad X1 Carbon", "小新 Pro 16", "Yoga 14s", "拯救者 Y9000P", "ThinkBook 16+"],
            "华为": ["MateBook X Pro", "MateBook 16s", "MateBook D 16", "MateBook 14"],
            "小米": ["RedmiBook Pro 16", "Xiaomi Book Air 14", "RedmiBook 14"],
            "华硕": ["ROG 魔霸新锐", "灵耀14 2024", "无畏Pro15", "天选5 Pro"],
            "惠普": ["暗影精灵10", "战99", "星Book Pro 14", "战X 14"],
            "Apple": ["MacBook Pro 16 M4", "MacBook Air 15 M4", "MacBook Pro 14 M4"],
        },
        "price_range": (3499, 12999),
        "prefix": "laptop",
    },
    "耳机/音频": {
        "brands": ["索尼", "华为", "小米", "漫步者", "森海塞尔", "Bose"],
        "models": {
            "索尼": ["WH-1000XM5", "WF-1000XM5", "WH-ULT900N", "LinkBuds S"],
            "华为": ["FreeBuds Pro 3", "FreeBuds 6i", "FreeClip", "FreeBuds Studio"],
            "小米": ["小米Buds 5 Pro", "Redmi Buds 5", "小米骨传导耳机"],
            "漫步者": ["NeoBuds Pro 3", "W820NB空间音频版", "LolliPods Pro"],
            "森海塞尔": ["Momentum 4", "CX Plus", "HD 660S2", "IE 600"],
            "Bose": ["QC Ultra", "QC 45", "Ultra Open Earbuds"],
        },
        "price_range": (99, 2999),
        "prefix": "earphone",
    },
    "智能手表": {
        "brands": ["华为", "小米", "OPPO", "Apple", "三星"],
        "models": {
            "华为": ["WATCH GT 4", "WATCH D2", "WATCH Ultimate", "WATCH FIT 3"],
            "小米": ["Watch S3", "Redmi Watch 5", "小米手环8 Pro"],
            "OPPO": ["Watch 4 Pro", "Watch Free 3", "Watch X2"],
            "Apple": ["Apple Watch Ultra 3", "Apple Watch Series 10", "Apple Watch SE 3"],
            "三星": ["Galaxy Watch7", "Galaxy Watch Ultra", "Galaxy Fit3"],
        },
        "price_range": (399, 3299),
        "prefix": "watch",
    },
    "相机": {
        "brands": ["索尼", "佳能", "尼康", "富士"],
        "models": {
            "索尼": ["A7M4", "A6700", "ZV-E10 II", "RX100 VII", "A7R5"],
            "佳能": ["EOS R6 Mark II", "EOS R8", "EOS R50", "PowerShot G7X III"],
            "尼康": ["Z6 III", "Z50 II", "Z30", "Zf"],
            "富士": ["X-T5", "X-S20", "X100VI", "GFX 100S II"],
        },
        "price_range": (2000, 15000),
        "prefix": "camera",
    },
    "家电": {
        "brands": ["美的", "格力", "海尔", "戴森", "小米"],
        "models": {
            "美的": ["空调 酷省电 Pro", "冰箱 BCD-508WTPZM", "洗碗机 GX1000Pro", "扫地机器人 V15 Pro"],
            "格力": ["空调 云锦-III", "空调扇 KS-0701D", "除湿机 DH20EH"],
            "海尔": ["冰箱 BCD-500WGHTD", "洗衣机 G10028BD14LS", "热水器 JSQ31-16KL7", "空调 劲爽 3匹"],
            "戴森": ["吸尘器 V15 Detect", "空气净化器 Big+Quiet", "吹风机 Supersonic", "电暖器 AM09"],
            "小米": ["空气净化器 4 Pro H", "净水器 1200G", "扫拖机器人 S20 Pro", "电视 S Pro 85"],
        },
        "price_range": (199, 8999),
        "prefix": "home",
    },
}

FEATURE_POOLS = {
    "手机": [
        "旗舰芯片", "高刷屏幕", "大底主摄", "长焦镜头", "卫星通信",
        "IP68防水", "无线充电", "屏下指纹", "高频PWM调光", "昆仑玻璃",
        "100W快充", "LTPO自适应刷新", "北斗卫星消息", "可变光圈", "AI影像",
    ],
    "笔记本电脑": [
        "轻薄金属机身", "高分高刷屏", "长续航", "满血性能释放", "双雷电4",
        "独立显卡", "人脸识别", "指纹电源键", "背光键盘", "Wi-Fi 7",
        "32GB大内存", "1TB高速固态", "液金散热", "OLED屏幕", "触控屏",
    ],
    "耳机/音频": [
        "主动降噪", "Hi-Res金标", "空间音频", "LDAC高清传输", "超长续航",
        "快充5分钟听2小时", "IPX5防水", "多点连接", "通话降噪", "人体工学设计",
    ],
    "智能手表": [
        "卫星定位", "心率血氧监测", "ECG心电图", "eSIM独立通话", "蓝牙通话",
        "体温检测", "运动模式丰富", "长续航", "AMOLED屏幕", "睡眠分析",
    ],
    "相机": [
        "全画幅传感器", "机身防抖", "4K120p视频", "AI对焦", "高速连拍",
        "翻转屏", "电子取景器", "防尘防滴", "双卡槽", "Wi-Fi图传",
    ],
    "家电": [
        "一级能效", "智能控制APP", "静音运行", "高温杀菌", "自清洁",
        "变频技术", "大容量", "快速加热", "多重过滤", "节能省电",
    ],
}

SPECS_POOLS = {
    "手机": [
        "6.82英寸OLED屏幕 | 120Hz刷新率 | 5000mAh电池 | 支持100W有线+50W无线充电",
        "6.73英寸AMOLED屏幕 | LTPO 1-120Hz | 4800mAh电池 | 88W有线快充",
        "6.67英寸屏幕 | 120Hz刷新率 | 5500mAh电池 | 120W超级闪充",
        "6.8英寸屏幕 | 144Hz刷新率 | 5000mAh电池 | 80W快充",
    ],
    "笔记本电脑": [
        "14英寸3K OLED屏 | Intel Core Ultra 9 | 32GB RAM | 1TB SSD | 75Wh电池",
        "16英寸2.5K屏 | AMD Ryzen 9 | 16GB RAM | 512GB SSD | RTX 4060独显",
        "14英寸2.8K屏 | Intel Core Ultra 7 | 16GB RAM | 1TB SSD | 65Wh电池",
    ],
    "耳机/音频": [
        "30小时续航 | Hi-Res金标认证 | LDAC传输 | -40dB主动降噪 | 支持快充",
        "24小时总续航 | 蓝牙5.3 | 自适应降噪 | IPX5防水 | 入耳检测",
        "40小时续航 | 40mm驱动单元 | 有线无线双模 | 折叠便携",
    ],
    "智能手表": [
        "1.43英寸AMOLED屏幕 | 14天续航 | GPS+北斗 | 100+运动模式 | 5ATM防水",
        "1.5英寸LTPO屏幕 | 7天续航 | eSIM独立通话 | 血氧+ECG | IP6X",
    ],
    "相机": [
        "3300万像素全画幅 | 五轴防抖 | 4K60p视频 | 759点相位对焦 | 双卡槽",
        "APS-C画幅 | 2600万像素 | 机身防抖 | 4K120p | 3英寸翻转屏",
    ],
    "家电": [
        "一级能效 | 变频技术 | 静音运行≤18dB | 智能APP远程控制 | 自清洁功能",
        "大容量 | 一级能效 | 高温杀菌 | 变频电机 | 10年包修",
    ],
}


def pick_one(items: list) -> str:
    return random.choice(items)


def pick_n(items: list, n: int) -> list[str]:
    pool = items.copy()
    random.shuffle(pool)
    return pool[:n]


def generate():
    products = []
    for category, cfg in CATEGORIES.items():
        for i in range(20):
            brand = pick_one(cfg["brands"])
            model = pick_one(cfg["models"][brand])
            name = f"{brand} {model}"
            price = round(random.uniform(*cfg["price_range"]), -1)  # round to 10

            specs = pick_one(SPECS_POOLS[category])
            features = pick_n(FEATURE_POOLS[category], random.randint(3, 5))

            descriptions = {
                "手机": f"{name}，搭载{specs.split('|')[0].strip()}，性能强劲，拍照出色，适合日常使用和游戏娱乐。",
                "笔记本电脑": f"{name}，{specs.split('|')[0].strip()}，办公娱乐两不误，轻薄便携，性能可靠。",
                "耳机/音频": f"{name}，{specs.split('|')[0].strip()}，音质出色，降噪强大，日常通勤和办公的理想选择。",
                "智能手表": f"{name}，{specs.split('|')[0].strip()}，健康管理和运动追踪全能助手，时尚外观。",
                "相机": f"{name}，{specs.split('|')[0].strip()}，画质出众，对焦迅速，摄影爱好者的理想选择。",
                "家电": f"{name}，{specs.split('|')[0].strip()}，节能环保，操作便捷，提升生活品质。",
            }

            products.append({
                "id": f"{cfg['prefix']}_{i+1:03d}",
                "name": name,
                "brand": brand,
                "category": category,
                "price": price,
                "description": descriptions[category],
                "specifications": specs,
                "features": features,
                "image_url": "",
            })

    out_path = os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        "data", "raw", "products.json",
    )
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(products, f, ensure_ascii=False, indent=2)

    print(f"Generated {len(products)} products -> {out_path}")
    # Summary
    for cat in CATEGORIES:
        count = sum(1 for p in products if p["category"] == cat)
        print(f"  {cat}: {count} items")


if __name__ == "__main__":
    generate()
