#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import json

data = {
    "knowledge_base": {
        "name": "灵山胜境知识库",
        "version": "2.0",
        "total_qa_pairs": 30,
        "last_updated": "2026-07-14",
        "categories": {
            "scenic_overview": {"name": "景区概览", "count": 5, "description": "景区基本信息、开放时间、票务、交通等"},
            "spot_introduction": {"name": "景点讲解", "count": 13, "description": "各景点详细介绍和讲解"},
            "history_culture": {"name": "历史文化", "count": 4, "description": "历史沿革、文化故事"},
            "faq": {"name": "常见问题", "count": 5, "description": "FAQ问答"},
            "personalized": {"name": "个性化知识", "count": 3, "description": "推荐路线、专题讲解"}
        }
    },
    "qa_pairs_sample": [
        {
            "id": "LS_001",
            "category": "scenic_overview",
            "question": "灵山胜境在哪里？",
            "question_variants": ["灵山胜境地址", "灵山胜境在哪个城市", "怎么去灵山胜境"],
            "answer": "灵山胜境位于江苏省无锡市太湖西北部的马山镇，地处秦履峰、青龙山、白虎山三山环抱之间，占地面积约30万平方米，是国家5A级旅游景区、世界佛教论坛永久会址。",
            "confidence": 0.98,
            "difficulty": "easy",
            "interest_tags": ["实用信息"],
            "keywords": ["位置", "地址", "无锡", "马山"]
        },
        {
            "id": "LS_002",
            "category": "scenic_overview",
            "question": "灵山胜境的开放时间是几点？",
            "question_variants": ["灵山胜境几点开门", "灵山胜境什么时候开门", "开放时间", "营业时间"],
            "answer": "灵山胜境通常开放时间为07:00-17:30（具体以景区公告为准）。建议上午9点前入园避开人流高峰，下午可观赏太湖日落。",
            "confidence": 0.95,
            "difficulty": "easy",
            "interest_tags": ["实用信息"],
            "keywords": ["开放", "时间", "开门"]
        },
        {
            "id": "LS_003",
            "category": "scenic_overview",
            "question": "灵山胜境门票多少钱？",
            "question_variants": ["门票价格", "票价", "灵山胜境门票多少", "需要多少钱"],
            "answer": "灵山胜境门票约为210元/人（具体价格以景区官方公告为准）。门票包含灵山大佛、九龙灌浴、灵山梵宫、五印坛城等核心景点。建议提前在官网预订。",
            "confidence": 0.95,
            "difficulty": "easy",
            "interest_tags": ["实用信息", "票务"],
            "keywords": ["门票", "价格", "票价"]
        },
        {
            "id": "LS_004",
            "category": "scenic_overview",
            "question": "灵山胜境怎么去最方便？",
            "question_variants": ["交通方式", "地铁", "公交", "自驾", "怎么走"],
            "answer": "前往灵山胜境的交通方式：自驾沪宁高速转沪宜高速，在马山出口下，导航至灵山胜境即可，景区设有多个停车场。公交无锡市区可乘坐88路、89路公交车直达灵山胜境。旅游专线无锡火车站有直达灵山胜境的旅游专线巴士。",
            "confidence": 0.95,
            "difficulty": "easy",
            "interest_tags": ["实用信息", "交通"],
            "keywords": ["交通", "自驾", "公交", "地铁"]
        },
        {
            "id": "LS_005",
            "category": "scenic_overview",
            "question": "灵山胜境最佳游览时间是什么时候？",
            "question_variants": ["什么时候去最好", "几月份去好", "季节推荐"],
            "answer": "灵山胜境最佳游览时间为春秋季节（3-5月、9-11月），气候宜人，温度适中。春季有樱花、桃花盛开，秋季有银杏金黄，景色美不胜收。建议避开节假日高峰，选择工作日游览。",
            "confidence": 0.95,
            "difficulty": "easy",
            "interest_tags": ["实用信息"],
            "keywords": ["时间", "季节", "春季", "秋季"]
        },
        {
            "id": "LS_006",
            "category": "spot_introduction",
            "question": "灵山大佛有多高？",
            "question_variants": ["灵山大佛高度", "大佛尺寸", "世界最高的佛"],
            "answer": "灵山大佛是世界最高露天青铜释迦牟尼立像，通高88米（佛体79米，莲花瓣9米），总高101.5米，总用铜量725吨。佛像右手施无畏印（除却众生痛苦），左手施与愿印（赐予众生欢乐）。登顶需走216级台阶，暗合佛教108烦恼与108愿望。",
            "confidence": 0.98,
            "difficulty": "medium",
            "interest_tags": ["景点介绍", "建筑艺术"],
            "keywords": ["灵山大佛", "高度", "88米", "青铜"]
        },
        {
            "id": "LS_007",
            "category": "spot_introduction",
            "question": "灵山大佛是谁建造的？",
            "question_variants": ["大佛建造者", "谁建的大佛", "灵山大佛历史"],
            "answer": "灵山大佛于1994年奠基，1997年11月15日落成开光。中国佛教协会会长赵朴初提出五方五佛之论，认为东方空缺，正待填补，遂建造灵山大佛。工程历时3年，采用现代高科技与传统工艺相结合的方式建造。",
            "confidence": 0.98,
            "difficulty": "medium",
            "interest_tags": ["历史深度"],
            "keywords": ["建造", "赵朴初", "1997年", "五方五佛"]
        },
        {
            "id": "LS_008",
            "category": "spot_introduction",
            "question": "九龙灌浴什么时候表演？",
            "question_variants": ["九龙灌浴时间", "表演场次", "几点有表演"],
            "answer": "九龙灌浴平日演出时间为10:00、11:30、13:30、15:00；周末及节假日增加演出场次（具体以景区广播通知为准），每场演出时长约15分钟。建议提前10分钟到场占位。",
            "confidence": 0.95,
            "difficulty": "easy",
            "interest_tags": ["实用信息", "表演"],
            "keywords": ["九龙灌浴", "表演", "时间"]
        },
        {
            "id": "LS_009",
            "category": "spot_introduction",
            "question": "九龙灌浴是什么？",
            "question_variants": ["九龙灌浴介绍", "九龙灌浴是什么", "有什么好看的"],
            "answer": "九龙灌浴是灵山胜境最具标志性的动态景观，依据本行经中释迦牟尼诞生的传说精心打造。大型音乐动态群雕由莲花铜雕、九条飞龙、八名供养人等核心元素组成，再现花开见佛，九龙沐浴的祥瑞景象。当佛之诞音乐响起时，莲花绽放，太子佛缓缓升起，九龙喷水，场面震撼。",
            "confidence": 0.98,
            "difficulty": "medium",
            "interest_tags": ["景点介绍", "佛教文化"],
            "keywords": ["九龙灌浴", "佛诞", "表演", "莲花"]
        },
        {
            "id": "LS_010",
            "category": "spot_introduction",
            "question": "灵山梵宫有什么特色？",
            "question_variants": ["灵山梵宫介绍", "梵宫有什么", "梵宫好看吗"],
            "answer": "灵山梵宫被誉为佛教艺术的卢浮宫，建筑面积7.2万平方米，造价18亿。内部汇集了东阳木雕、敦煌壁画、扬州漆器、景泰蓝等多种传统工艺。穹顶天象图28米高，用100公斤纯金绘制，148尊飞天姿态各异。华藏世界琉璃壁画更是当代佛教艺术巅峰之作。",
            "confidence": 0.98,
            "difficulty": "medium",
            "interest_tags": ["景点介绍", "建筑艺术"],
            "keywords": ["灵山梵宫", "艺术", "木雕", "琉璃"]
        },
        {
            "id": "LS_011",
            "category": "spot_introduction",
            "question": "灵山梵宫的吉祥颂演出时间是什么时候？",
            "question_variants": ["吉祥颂演出", "梵宫表演时间", "有什么演出"],
            "answer": "吉祥颂演出每日10:35、11:30、14:00、16:00（以景区公告为准），时长约20分钟。演出在梵宫圣坛内进行，运用全息投影、水雾等现代科技，演绎佛陀修行成佛的故事。",
            "confidence": 0.95,
            "difficulty": "easy",
            "interest_tags": ["实用信息", "表演"],
            "keywords": ["吉祥颂", "演出", "梵宫"]
        },
        {
            "id": "LS_012",
            "category": "spot_introduction",
            "question": "五印坛城是什么？",
            "question_variants": ["五印坛城介绍", "坛城是什么", "藏传佛教"],
            "answer": "五印坛城是藏传佛教文化的瑰宝，展示了藏传佛教建筑艺术。坛城融合了藏式建筑风格，内部供奉五方五佛，设有转经廊。游客可以在此体验转经一圈，福慧双增的祈福文化。",
            "confidence": 0.95,
            "difficulty": "medium",
            "interest_tags": ["景点介绍", "佛教文化"],
            "keywords": ["五印坛城", "藏传佛教", "转经筒"]
        },
        {
            "id": "LS_013",
            "category": "spot_introduction",
            "question": "祥符禅寺有什么历史？",
            "question_variants": ["祥符禅寺历史", "古刹历史", "千年古刹"],
            "answer": "祥符禅寺是千年古刹，历史可追溯至唐代贞观年间。唐玄奘法师西行取经归来，见此地与印度灵鹫山相似，赐名小灵山，并嘱咐弟子在此兴建道场。北宋大中祥符年间（1008-1016年）宋真宗赐额祥符禅寺。寺院历经兴废，现存千年银杏和六角古井。",
            "confidence": 0.98,
            "difficulty": "medium",
            "interest_tags": ["历史深度", "佛教文化"],
            "keywords": ["祥符禅寺", "玄奘", "唐代", "千年"]
        },
        {
            "id": "LS_014",
            "category": "spot_introduction",
            "question": "什么是天下第一掌？",
            "question_variants": ["佛手广场", "天下第一掌", "摸掌祈福"],
            "answer": "天下第一掌是灵山大佛右手的复制品，高11.7米，宽5.5米，矗立在佛手广场。游客可以伸手触摸佛掌，寓意沾福气、保平安，与抱佛脚并称灵山两大祈福体验。",
            "confidence": 0.98,
            "difficulty": "easy",
            "interest_tags": ["景点介绍", "祈福"],
            "keywords": ["天下第一掌", "佛手", "祈福"]
        },
        {
            "id": "LS_015",
            "category": "spot_introduction",
            "question": "阿育王柱是什么？",
            "question_variants": ["阿育王柱介绍", "阿育王柱在哪"],
            "answer": "阿育王柱通高16.9米，直径1.8米，总重量达180吨，采用整块优质花岗岩一次性雕刻而成。柱头雕刻四头朝向不同方向的狮子，象征佛法向世界各地传播，纪念佛法东传的历史，是佛教从印度传入中国的重要象征。",
            "confidence": 0.95,
            "difficulty": "medium",
            "interest_tags": ["景点介绍", "佛教文化"],
            "keywords": ["阿育王柱", "佛教", "石柱"]
        },
        {
            "id": "LS_016",
            "category": "spot_introduction",
            "question": "降魔浮雕讲述的是什么故事？",
            "question_variants": ["降魔浮雕介绍", "浮雕内容", "佛陀成道"],
            "answer": "降魔浮雕长26米，高4.6米，生动再现佛陀在菩提树下静坐修行，战胜魔王波旬各种诱惑与威胁，最终觉悟成佛的艰辛历程。浮雕采用高浮雕与浅浮雕相结合的手法，雕刻细节极为丰富，是佛教艺术中的珍品。",
            "confidence": 0.95,
            "difficulty": "medium",
            "interest_tags": ["景点介绍", "佛教文化", "艺术"],
            "keywords": ["降魔浮雕", "佛陀", "成道", "浮雕"]
        },
        {
            "id": "LS_017",
            "category": "spot_introduction",
            "question": "菩提大道有什么特色？",
            "question_variants": ["菩提大道介绍", "菩提树", "风景"],
            "answer": "菩提大道是连接景区入口与核心景观的主干道，全长约500米，两侧种植菩提树。春季菩提花开时景致绝美，是景区内最具禅意的步道之一。游客可在此感受禅意清幽，聆听菩提叶作响的自然之声。",
            "confidence": 0.95,
            "difficulty": "easy",
            "interest_tags": ["景点介绍", "自然风光"],
            "keywords": ["菩提大道", "菩提树", "风景"]
        },
        {
            "id": "LS_018",
            "category": "spot_introduction",
            "question": "百子戏弥勒是什么？",
            "question_variants": ["百子戏弥勒介绍", "弥勒佛", "雕塑"],
            "answer": "百子戏弥勒是景区内一处大型青铜雕塑，弥勒佛笑容可掬、盘腿而坐，周围环绕着100个形态各异的孩童雕塑，体现了佛教皆大欢喜的理念，展现生活百态，充满童趣与欢乐氛围，是亲子家庭必到的打卡点。",
            "confidence": 0.95,
            "difficulty": "easy",
            "interest_tags": ["景点介绍", "亲子"],
            "keywords": ["百子戏弥勒", "弥勒佛", "雕塑"]
        },
        {
            "id": "LS_019",
            "category": "history_culture",
            "question": "灵山胜境是怎么来的？",
            "question_variants": ["灵山胜境历史", "起源", "怎么建造的"],
            "answer": "灵山胜境历史可追溯至1300多年前的唐代贞观年间。唐玄奘法师西行取经归来，见此地层峦丛翠，曲水净秀，山形酷似印度灵鹫山，遂将所译大般若经中的灵鹫胜境之名赐予此地，命名为小灵山。1994年修复祥符禅寺、建造灵山大佛工程奠基，历经三期建设，形成如今规模。",
            "confidence": 0.98,
            "difficulty": "medium",
            "interest_tags": ["历史深度"],
            "keywords": ["历史", "玄奘", "唐代", "起源"]
        },
        {
            "id": "LS_020",
            "category": "history_culture",
            "question": "灵山胜境为什么被称为东方佛国？",
            "question_variants": ["东方佛国", "佛教圣地", "佛国"],
            "answer": "灵山胜境是国家5A级旅游景区、世界佛教论坛永久会址，被誉为东方佛国和太湖佛国。景区以小灵山佛教渊源为根基，融合汉传佛教与藏传佛教文化精髓，建有灵山大佛、祥符禅寺、灵山梵宫、五印坛城等核心景点，是集信仰、艺术、文化、旅游于一体的综合性佛教文化景区。",
            "confidence": 0.95,
            "difficulty": "medium",
            "interest_tags": ["历史深度", "佛教文化"],
            "keywords": ["东方佛国", "佛教", "5A"]
        },
        {
            "id": "LS_021",
            "category": "history_culture",
            "question": "什么是五方五佛？",
            "question_variants": ["五方五佛概念", "五方五佛含义"],
            "answer": "五方五佛是中国佛教的重要理念。中国佛教协会会长赵朴初提出东方缺少大佛，遂建造灵山大佛。灵山大佛与香港天坛大佛、四川乐山大佛、山西云冈大佛、河南龙门大佛共同构成中国佛教的五大佛像格局，象征着佛教文化在中国的广泛传播。",
            "confidence": 0.95,
            "difficulty": "medium",
            "interest_tags": ["佛教文化"],
            "keywords": ["五方五佛", "佛教", "大佛"]
        },
        {
            "id": "LS_022",
            "category": "history_culture",
            "question": "灵山梵宫为什么被称为佛教艺术的卢浮宫？",
            "question_variants": ["梵宫艺术", "佛教卢浮宫"],
            "answer": "灵山梵宫融合了菩提伽耶塔风格与中国石窟艺术，内部汇集了东阳木雕、敦煌壁画、扬州漆器、景泰蓝须弥灯、寿山石雕、景德镇青花斗彩缸等多种传统工艺，同时运用光学、声学、力学等现代科技，打造出沉浸式的佛教文化体验，被誉为佛教艺术的卢浮宫。",
            "confidence": 0.95,
            "difficulty": "medium",
            "interest_tags": ["建筑艺术", "佛教文化"],
            "keywords": ["灵山梵宫", "艺术", "木雕", "卢浮宫"]
        },
        {
            "id": "LS_023",
            "category": "faq",
            "question": "灵山胜境可以抱佛脚吗？",
            "question_variants": ["抱佛脚", "登顶", "抱佛"],
            "answer": "可以！登顶灵山大佛后可以抱佛脚，这是灵山两大祈福体验之一（另一个是摸天下第一掌）。抱佛脚寓意抱抱佛脚，烦恼全消，登顶还可俯瞰太湖全景，感受大佛的宏伟气势。",
            "confidence": 0.98,
            "difficulty": "easy",
            "interest_tags": ["实用信息", "祈福"],
            "keywords": ["抱佛脚", "登顶", "祈福"]
        },
        {
            "id": "LS_024",
            "category": "faq",
            "question": "灵山胜境有素斋吗？",
            "question_variants": ["素斋", "素面", "吃饭", "餐饮"],
            "answer": "灵山胜境内有多个餐饮点提供素斋：梵宫素斋自助（约50元/位）、素面套餐（约35元/位）、灵山精舍素斋（环境优雅，菜品精致）。素斋清淡雅致，体验佛门饮食文化，是景区的一大特色。",
            "confidence": 0.95,
            "difficulty": "easy",
            "interest_tags": ["实用信息", "餐饮"],
            "keywords": ["素斋", "素面", "餐饮", "吃饭"]
        },
        {
            "id": "LS_025",
            "category": "faq",
            "question": "灵山胜境需要玩多久？",
            "question_variants": ["游览时间", "玩多久", "需要多长时间"],
            "answer": "灵山胜境游览时间建议：亲子家庭路线约4小时，自然风光爱好者路线约5小时，历史文化爱好者路线约6小时（深度游）。建议上午9点前入园，可根据时间和兴趣选择合适的路线。",
            "confidence": 0.95,
            "difficulty": "easy",
            "interest_tags": ["实用信息"],
            "keywords": ["时间", "游览", "时长"]
        },
        {
            "id": "LS_026",
            "category": "faq",
            "question": "灵山胜境有导游讲解吗？",
            "question_variants": ["导游", "讲解", "讲解服务"],
            "answer": "景区提供导游讲解服务，价格约300元起（以景区实际价格为准），适合希望深入了解景区历史文化的游客。也可租用自助讲解器或下载景区官方APP获取讲解。",
            "confidence": 0.95,
            "difficulty": "easy",
            "interest_tags": ["实用信息"],
            "keywords": ["导游", "讲解", "服务"]
        },
        {
            "id": "LS_027",
            "category": "faq",
            "question": "灵山胜境可以带小孩吗？",
            "question_variants": ["亲子", "小孩", "儿童", "适合孩子吗"],
            "answer": "非常适合！景区有专门的亲子家庭路线（4小时轻松游），包含九龙灌浴表演、佛手广场摸掌、百子戏弥勒互动、梵宫艺术欣赏、五印坛城体验等项目。让孩子在轻松愉快的氛围中理解佛教文化，培养探索精神。",
            "confidence": 0.95,
            "difficulty": "easy",
            "interest_tags": ["实用信息", "亲子"],
            "keywords": ["亲子", "小孩", "儿童", "家庭"]
        },
        {
            "id": "LS_028",
            "category": "personalized",
            "question": "历史文化爱好者怎么游览灵山胜境？",
            "question_variants": ["历史路线", "文化游", "深度游"],
            "answer": "历史文化爱好者路线（6小时深度游）：南门入园→灵山大照壁→胜境广场→佛手广场→祥符禅寺（千年古刹历史讲解）→杏坛广场→佛前广场→灵山大佛（佛教造像艺术解析）→灵山梵宫（佛教艺术殿堂深度游）→五印坛城→三圣殿→出口。重点了解玄奘法师与小灵山的渊源、灵山大佛的五方五佛理念、梵宫的艺术价值。",
            "confidence": 0.95,
            "difficulty": "medium",
            "interest_tags": ["个性化推荐"],
            "keywords": ["路线", "历史", "文化", "深度游"]
        },
        {
            "id": "LS_029",
            "category": "personalized",
            "question": "亲子家庭怎么游览灵山胜境？",
            "question_variants": ["亲子路线", "家庭游", "小孩游玩"],
            "answer": "亲子家庭路线（4小时轻松游）：南门入园→九龙灌浴（观赏动态表演）→佛手广场（摸天下第一掌）→百子戏弥勒（亲子互动）→梵宫（欣赏艺术作品）→五印坛城（体验藏式文化）→出口。特色体验：抱佛脚培养勇气、观看吉祥颂演出激发兴趣、品尝特色素面。",
            "confidence": 0.95,
            "difficulty": "easy",
            "interest_tags": ["个性化推荐", "亲子"],
            "keywords": ["亲子", "家庭", "路线", "小孩"]
        },
        {
            "id": "LS_030",
            "category": "personalized",
            "question": "自然风光爱好者怎么游览灵山胜境？",
            "question_variants": ["自然风光路线", "风景游", "摄影"],
            "answer": "自然风光爱好者路线（5小时全景游）：南门入园→佛足坛→九龙灌浴（观赏表演）→菩提大道（欣赏太湖风光）→灵山大佛（登顶俯瞰全景）→曼飞龙塔（园林景观）→灵山精舍（禅意园林）→梵宫广场→出口。在菩提大道欣赏太湖与青龙山、白虎山的自然风貌，在大佛平台拍摄太湖日落。",
            "confidence": 0.95,
            "difficulty": "medium",
            "interest_tags": ["个性化推荐", "自然风光"],
            "keywords": ["自然", "风光", "路线", "摄影"]
        }
    ],
    "knowledge_items_sample": [
        {
            "id": "KN_001",
            "category": "景区基础信息",
            "title": "灵山胜境景区概况",
            "content": "灵山胜境坐落于江苏省无锡市太湖西北部的马山镇，地处秦履峰、青龙山、白虎山三山环抱之间，占地面积约30万平方米，是国家5A级旅游景区、世界佛教论坛永久会址，被誉为东方佛国和太湖佛国。景区历史可追溯至1300多年前的唐代贞观年间，与玄奘法师西行取经的壮举紧密相连。1994年启动修复祥符禅寺、建造灵山大佛工程，历经三期建设，现已成为集信仰、艺术、文化、旅游于一体的综合性佛教文化景区。",
            "tags": ["灵山胜境", "基本介绍", "5A景区", "世界佛教论坛"],
            "interest_tags": ["实用信息", "历史文化"],
            "source": "景区官方资料",
            "confidence_threshold": 0.95
        },
        {
            "id": "KN_002",
            "category": "景点讲解",
            "title": "灵山大佛详解",
            "content": "灵山大佛是世界最高露天青铜释迦牟尼立像，通高88米（佛体79米，莲花瓣9米），总高101.5米，总用铜量725吨。佛像右手施无畏印（除却众生痛苦），左手施与愿印（赐予众生欢乐）。216级登云道暗合佛教108烦恼与108愿望，分为两段，前段108级为烦恼尽除，后段108级为愿望圆满。大佛采用现代高科技与传统工艺相结合的方式建造，历时3年（1994-1997年），于1997年11月15日落成开光。",
            "tags": ["灵山大佛", "青铜佛像", "88米", "世界之最"],
            "interest_tags": ["景点介绍", "建筑艺术", "佛教文化"],
            "source": "景区官方资料",
            "confidence_threshold": 0.98
        },
        {
            "id": "KN_003",
            "category": "景点讲解",
            "title": "灵山梵宫详解",
            "content": "灵山梵宫被誉为佛教艺术的卢浮宫，建筑面积7.2万平方米，造价18亿，外观以华藏塔风格为主，融合了石窟与传统佛教建筑元素，顶部五座莲花圣塔象征五方五佛。核心艺术包括：穹顶天象图（28米高星空穹顶，用100公斤纯金绘制，148尊飞天姿态各异）、华藏世界琉璃壁画（160块琉璃构件，2000吨琉璃熔铸，翡翠镶嵌的菩提叶脉络）、东阳木雕群（以贵重金丝楠木为主材）。梵宫是世界佛教论坛主会场。",
            "tags": ["灵山梵宫", "艺术", "木雕", "琉璃", "世界佛教论坛"],
            "interest_tags": ["建筑艺术", "佛教文化"],
            "source": "景区官方资料",
            "confidence_threshold": 0.98
        },
        {
            "id": "KN_004",
            "category": "景点讲解",
            "title": "九龙灌浴详解",
            "content": "九龙灌浴是灵山胜境最具标志性的动态景观，总高27.5米，青铜重量260吨，中央为7.2米高鎏金太子佛像。依据本行经中释迦牟尼诞生的传说精心打造，生动再现花开见佛，九龙沐浴的祥瑞景象。当专属背景音乐佛之诞响起时，莲花铜雕缓缓绽放，太子佛从莲花中缓缓升起并自转一周，九条飞龙同时喷出水柱，高达数十米，精准沐浴在太子佛身上，整个场景震撼人心。平日演出时间为10:00、11:30、13:30、15:00，每场约15分钟。",
            "tags": ["九龙灌浴", "佛诞", "动态景观", "表演"],
            "interest_tags": ["景点介绍", "佛教文化", "表演"],
            "source": "景区官方资料",
            "confidence_threshold": 0.98
        },
        {
            "id": "KN_005",
            "category": "历史文化",
            "title": "小灵山的佛教缘起",
            "content": "唐贞观年间，玄奘法师西行取经归来，携大乘佛法东传，途经马山时，见此地层峦丛翠，曲水净秀，山形酷似印度灵鹫山，顿觉此地与佛法渊源深厚，遂将所译大般若经中的灵鹫胜境之名赐予此地，命名为小灵山，并嘱咐大弟子窥基法师在此住持道场，兴建小灵山庵，奠定了此地的佛教根基。寺院选址颇具禅意：背靠灵山主峰，面朝太湖三万顷碧波，左右青龙白虎二山环抱，形成前有照、后有靠、左右有抱的风水格局。",
            "tags": ["玄奘", "小灵山", "唐代", "佛教渊源"],
            "interest_tags": ["历史深度", "佛教文化"],
            "source": "景区官方资料",
            "confidence_threshold": 0.98
        }
    ],
    "confidence_thresholds": {
        "excellent": {"min": 0.95, "label": "高度可靠"},
        "good": {"min": 0.85, "label": "比较可靠"},
        "fair": {"min": 0.7, "label": "一般可靠"},
        "needs_review": {"min": 0, "label": "需要人工审核"}
    },
    "quality_metrics": {
        "completeness": "知识覆盖度 >= 95%",
        "accuracy": "内容准确率 >= 98%",
        "timeliness": "信息更新周期 <= 3个月",
        "coverage_targets": {
            "景区概览": "20条QA",
            "景点讲解": "40条QA",
            "历史文化": "20条QA",
            "常见问题": "15条QA",
            "个性化知识": "5条QA"
        }
    }
}

with open('e:/AItest/backend/sdb.json', 'w', encoding='utf-8') as f:
    json.dump(data, f, ensure_ascii=False, indent=2)

print('sdb.json created successfully!')