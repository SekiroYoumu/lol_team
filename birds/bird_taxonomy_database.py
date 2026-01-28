#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
鸟类分类学和保护等级数据库
基于懂鸟网站(dongniao.net)的IOC 14.1分类系统和国家重点保护野生动物名录(2021年版)
"""

# 鸟类分类学目的顺序 (基于IOC 14.1)
BIRD_ORDER_SEQUENCE = [
    "鸵鸟目",      # Struthioniformes
    "美洲鸵鸟目",   # Rheiformes
    "鹬鸵目",      # Apterygiformes
    "鹤鸵目",      # Casuariiformes
    "䳍形目",      # Tinamiformes
    "雁形目",      # Anseriformes
    "鸡形目",      # Galliformes
    "潜鸟目",      # Gaviiformes
    "企鹅目",      # Sphenisciformes
    "鹱形目",      # Procellariiformes
    "䴙䴘目",      # Podicipediformes
    "红鹳目",      # Phoenicopteriformes
    "鹲形目",      # Phaethontiformes
    "鹳形目",      # Ciconiiformes
    "鹈鹕目",      # Pelecaniformes
    "鲣鸟目",      # Suliformes
    "鹰形目",      # Accipitriformes
    "鸮形目",      # Strigiformes
    "鸨形目",      # Otidiformes
    "拟鹑目",      # Mesitornithiformes
    "叫鹤目",      # Cariamiformes
    "日鳽目",      # Eurypygiformes
    "鹤形目",      # Gruiformes
    "鸻形目",      # Charadriiformes
    "沙鸡目",      # Pterocliformes
    "鸽形目",      # Columbiformes
    "麝雉目",      # Opisthocomiformes
    "蕉鹃目",      # Musophagiformes
    "鹃形目",      # Cuculiformes
    "蛙口夜鹰目",   # Podargiformes
    "油夜鹰目",     # Steatornithiformes
    "钩嘴夜鹰目",   # Nyctibiiformes
    "夜鹰目",      # Caprimulgiformes
    "裸鼻夜鹰目",   # Aegotheliformes
    "雨燕目",      # Apodiformes
    "鼠鸟目",      # Coliiformes
    "咬鹃目",      # Trogoniformes
    "鹃三宝鸟目",   # Leptosomiformes
    "佛法僧目",     # Coraciiformes
    "犀鸟目",      # Bucerotiformes
    "啄木鸟目",     # Piciformes
    "隼形目",      # Falconiformes
    "雀形目",      # Passeriformes
]

# 鸟类分类学科的信息 (基于IOC 14.1)
BIRD_FAMILY_INFO = {
    # 鸵鸟目 Struthioniformes
    "鸵鸟科": {"order": "鸵鸟目", "english": "Ostriches", "latin": "Struthionidae"},
    
    # 美洲鸵鸟目 Rheiformes
    "美洲鸵鸟科": {"order": "美洲鸵鸟目", "english": "Rheas", "latin": "Rheidae"},
    
    # 鹬鸵目 Apterygiformes
    "鹬鸵科": {"order": "鹬鸵目", "english": "Kiwis", "latin": "Apterygidae"},
    
    # 鹤鸵目 Casuariiformes
    "鹤鸵科": {"order": "鹤鸵目", "english": "Cassowaries, Emu", "latin": "Casuariidae"},
    
    # 䳍形目 Tinamiformes
    "䳍科": {"order": "䳍形目", "english": "Tinamous", "latin": "Tinamidae"},
    
    # 雁形目 Anseriformes
    "叫鸭科": {"order": "雁形目", "english": "Screamers", "latin": "Anhimidae"},
    "鹊雁科": {"order": "雁形目", "english": "Magpie Goose", "latin": "Anseranatidae"},
    "鸭科": {"order": "雁形目", "english": "Ducks, Geese, Swans", "latin": "Anatidae"},
    
    # 鸡形目 Galliformes
    "冢雉科": {"order": "鸡形目", "english": "Megapodes", "latin": "Megapodiidae"},
    "凤冠雉科": {"order": "鸡形目", "english": "Chachalacas, Curassows, Guans", "latin": "Cracidae"},
    "珠鸡科": {"order": "鸡形目", "english": "Guineafowl", "latin": "Numididae"},
    "齿鹑科": {"order": "鸡形目", "english": "New World Quail", "latin": "Odontophoridae"},
    "雉科": {"order": "鸡形目", "english": "Pheasants and Allies", "latin": "Phasianidae"},
    
    # 潜鸟目 Gaviiformes
    "潜鸟科": {"order": "潜鸟目", "english": "Loons", "latin": "Gaviidae"},
    
    # 企鹅目 Sphenisciformes
    "企鹅科": {"order": "企鹅目", "english": "Penguins", "latin": "Spheniscidae"},
    
    # 鹱形目 Procellariiformes
    "洋海燕科": {"order": "鹱形目", "english": "Austral Storm Petrels", "latin": "Oceanitidae"},
    "信天翁科": {"order": "鹱形目", "english": "Albatrosses", "latin": "Diomedeidae"},
    "海燕科": {"order": "鹱形目", "english": "Northern Storm Petrels", "latin": "Hydrobatidae"},
    "鹱科": {"order": "鹱形目", "english": "Petrels, Shearwaters, Diving Petrels", "latin": "Procellariidae"},
    
    # 䴙䴘目 Podicipediformes
    "䴙䴘科": {"order": "䴙䴘目", "english": "Grebes", "latin": "Podicipedidae"},
    
    # 红鹳目 Phoenicopteriformes
    "红鹳科": {"order": "红鹳目", "english": "Flamingos", "latin": "Phoenicopteridae"},
    
    # 鹲形目 Phaethontiformes
    "鹲科": {"order": "鹲形目", "english": "Tropicbirds", "latin": "Phaethontidae"},
    
    # 鹳形目 Ciconiiformes
    "鹳科": {"order": "鹳形目", "english": "Storks", "latin": "Ciconiidae"},
    
    # 鹈鹕目 Pelecaniformes
    "鹮科": {"order": "鹈鹕目", "english": "Ibises, Spoonbills", "latin": "Threskiornithidae"},
    "鹭科": {"order": "鹈鹕目", "english": "Herons, Bitterns", "latin": "Ardeidae"},
    "锤头鹳科": {"order": "鹈鹕目", "english": "Hamerkop", "latin": "Scopidae"},
    "鲸头鹳科": {"order": "鹈鹕目", "english": "Shoebill", "latin": "Balaenicipitidae"},
    "鹈鹕科": {"order": "鹈鹕目", "english": "Pelicans", "latin": "Pelecanidae"},
    
    # 鲣鸟目 Suliformes
    "军舰鸟科": {"order": "鲣鸟目", "english": "Frigatebirds", "latin": "Fregatidae"},
    "鲣鸟科": {"order": "鲣鸟目", "english": "Gannets, Boobies", "latin": "Sulidae"},
    "鸬鹚科": {"order": "鲣鸟目", "english": "Cormorants, Shags", "latin": "Phalacrocoracidae"},
    "蛇鹈科": {"order": "鲣鸟目", "english": "Anhingas, Darters", "latin": "Anhingidae"},
    
    # 鹰形目 Accipitriformes
    "美洲鹫科": {"order": "鹰形目", "english": "New World Vultures", "latin": "Cathartidae"},
    "鹭鹰科": {"order": "鹰形目", "english": "Secretarybird", "latin": "Sagittariidae"},
    "鹗科": {"order": "鹰形目", "english": "Ospreys", "latin": "Pandionidae"},
    "鹰科": {"order": "鹰形目", "english": "Kites, Hawks, Eagles", "latin": "Accipitridae"},
    
    # 鸨形目 Otidiformes
    "鸨科": {"order": "鸨形目", "english": "Bustards", "latin": "Otididae"},
    
    # 拟鹑目 Mesitornithiformes
    "拟鹑科": {"order": "拟鹑目", "english": "Mesites", "latin": "Mesitornithidae"},
    
    # 叫鹤目 Cariamiformes
    "叫鹤科": {"order": "叫鹤目", "english": "Seriemas", "latin": "Cariamidae"},
    
    # 日鳽目 Eurypygiformes
    "鹭鹤科": {"order": "日鳽目", "english": "Kagu", "latin": "Rhynochetidae"},
    "日鳽科": {"order": "日鳽目", "english": "Sunbittern", "latin": "Eurypygidae"},
    
    # 鹤形目 Gruiformes
    "秧鸡科": {"order": "鹤形目", "english": "Rails, Crakes, Coots", "latin": "Rallidae"},
    "侏秧鸡科": {"order": "鹤形目", "english": "Flufftails", "latin": "Sarothruridae"},
    "日䴘科": {"order": "鹤形目", "english": "Finfoots", "latin": "Heliornithidae"},
    "喇叭鸟科": {"order": "鹤形目", "english": "Trumpeters", "latin": "Psophiidae"},
    "鹤科": {"order": "鹤形目", "english": "Cranes", "latin": "Gruidae"},
    "秧鹤科": {"order": "鹤形目", "english": "Limpkin", "latin": "Aramidae"},
    
    # 鸻形目 Charadriiformes
    "三趾鹑科": {"order": "鸻形目", "english": "Buttonquail", "latin": "Turnicidae"},
    "石鸻科": {"order": "鸻形目", "english": "Stone-curlews, Thick-knees", "latin": "Burhinidae"},
    "鞘嘴鸥科": {"order": "鸻形目", "english": "Sheathbills", "latin": "Chionidae"},
    "麦哲伦鸻科": {"order": "鸻形目", "english": "Magellanic Plover", "latin": "Pluvianellidae"},
    "蛎鹬科": {"order": "鸻形目", "english": "Oystercatchers", "latin": "Haematopodidae"},
    "蟹鸻科": {"order": "鸻形目", "english": "Crab-plover", "latin": "Dromadidae"},
    "鹮嘴鹬科": {"order": "鸻形目", "english": "Ibisbill", "latin": "Ibidorhynchidae"},
    "反嘴鹬科": {"order": "鸻形目", "english": "Stilts, Avocets", "latin": "Recurvirostridae"},
    "鸻科": {"order": "鸻形目", "english": "Plovers", "latin": "Charadriidae"},
    "埃及燕鸻科": {"order": "鸻形目", "english": "Egyptian Plover", "latin": "Pluvianidae"},
    "彩鹬科": {"order": "鸻形目", "english": "Painted-snipes", "latin": "Rostratulidae"},
    "水雉科": {"order": "鸻形目", "english": "Jacanas", "latin": "Jacanidae"},
    "领鹑科": {"order": "鸻形目", "english": "Plains-wanderer", "latin": "Pedionomidae"},
    "籽鹬科": {"order": "鸻形目", "english": "Seedsnipes", "latin": "Thinocoridae"},
    "丘鹬科": {"order": "鸻形目", "english": "Sandpipers, Snipes", "latin": "Scolopacidae"},
    "燕鸻科": {"order": "鸻形目", "english": "Coursers, Pratincoles", "latin": "Glareolidae"},
    "鸥科": {"order": "鸻形目", "english": "Gulls, Terns, Skimmers", "latin": "Laridae"},
    "贼鸥科": {"order": "鸻形目", "english": "Skuas", "latin": "Stercorariidae"},
    "海雀科": {"order": "鸻形目", "english": "Auks", "latin": "Alcidae"},
    
    # 沙鸡目 Pterocliformes
    "沙鸡科": {"order": "沙鸡目", "english": "Sandgrouse", "latin": "Pteroclidae"},
    
    # 鸽形目 Columbiformes
    "鸠鸽科": {"order": "鸽形目", "english": "Pigeons, Doves", "latin": "Columbidae"},
    
    # 麝雉目 Opisthocomiformes
    "麝雉科": {"order": "麝雉目", "english": "Hoatzin", "latin": "Opisthocomidae"},
    
    # 蕉鹃目 Musophagiformes
    "蕉鹃科": {"order": "蕉鹃目", "english": "Turacos", "latin": "Musophagidae"},
    
    # 鹃形目 Cuculiformes
    "杜鹃科": {"order": "鹃形目", "english": "Cuckoos", "latin": "Cuculidae"},
    
    # 鸮形目 Strigiformes
    "仓鸮科": {"order": "鸮形目", "english": "Barn Owls", "latin": "Tytonidae"},
    "鸱鸮科": {"order": "鸮形目", "english": "Owls", "latin": "Strigidae"},
    
    # 蛙口夜鹰目 Podargiformes
    "蛙口夜鹰科": {"order": "蛙口夜鹰目", "english": "Frogmouths", "latin": "Podargidae"},
    
    # 油夜鹰目 Steatornithiformes
    "油夜鹰科": {"order": "油夜鹰目", "english": "Oilbird", "latin": "Steatornithidae"},
    
    # 钩嘴夜鹰目 Nyctibiiformes
    "钩嘴夜鹰科": {"order": "钩嘴夜鹰目", "english": "Potoos", "latin": "Nyctibiidae"},
    
    # 夜鹰目 Caprimulgiformes
    "夜鹰科": {"order": "夜鹰目", "english": "Nightjars", "latin": "Caprimulgidae"},
    
    # 裸鼻夜鹰目 Aegotheliformes
    "裸鼻夜鹰科": {"order": "裸鼻夜鹰目", "english": "Owlet-nightjars", "latin": "Aegothelidae"},
    
    # 雨燕目 Apodiformes
    "树燕科": {"order": "雨燕目", "english": "Treeswifts", "latin": "Hemiprocnidae"},
    "雨燕科": {"order": "雨燕目", "english": "Swifts", "latin": "Apodidae"},
    "蜂鸟科": {"order": "雨燕目", "english": "Hummingbirds", "latin": "Trochilidae"},
    
    # 鼠鸟目 Coliiformes
    "鼠鸟科": {"order": "鼠鸟目", "english": "Mousebirds", "latin": "Coliidae"},
    
    # 咬鹃目 Trogoniformes
    "咬鹃科": {"order": "咬鹃目", "english": "Trogons", "latin": "Trogonidae"},
    
    # 鹃三宝鸟目 Leptosomiformes
    "鹃三宝鸟科": {"order": "鹃三宝鸟目", "english": "Cuckoo Roller", "latin": "Leptosomidae"},
    
    # 佛法僧目 Coraciiformes
    "佛法僧科": {"order": "佛法僧目", "english": "Rollers", "latin": "Coraciidae"},
    "地三宝鸟科": {"order": "佛法僧目", "english": "Ground Rollers", "latin": "Brachypteraciidae"},
    "翠鸟科": {"order": "佛法僧目", "english": "Kingfishers", "latin": "Alcedinidae"},
    "短尾鴗科": {"order": "佛法僧目", "english": "Todies", "latin": "Todidae"},
    "翠鴗科": {"order": "佛法僧目", "english": "Motmots", "latin": "Momotidae"},
    "蜂虎科": {"order": "佛法僧目", "english": "Bee-eaters", "latin": "Meropidae"},
    
    # 犀鸟目 Bucerotiformes
    "戴胜科": {"order": "犀鸟目", "english": "Hoopoes", "latin": "Upupidae"},
    "林戴胜科": {"order": "犀鸟目", "english": "Wood Hoopoes", "latin": "Phoeniculidae"},
    "地犀鸟科": {"order": "犀鸟目", "english": "Ground Hornbills", "latin": "Bucorvidae"},
    "犀鸟科": {"order": "犀鸟目", "english": "Hornbills", "latin": "Bucerotidae"},
    
    # 啄木鸟目 Piciformes
    "响蜜鴷科": {"order": "啄木鸟目", "english": "Honeyguides", "latin": "Indicatoridae"},
    "拟鴷科": {"order": "啄木鸟目", "english": "Puffbirds", "latin": "Bucconidae"},
    "喷鴷科": {"order": "啄木鸟目", "english": "Jacamars", "latin": "Galbulidae"},
    "鵎鵼科": {"order": "啄木鸟目", "english": "Barbets", "latin": "Capitonidae"},
    "须鴷科": {"order": "啄木鸟目", "english": "Asian Barbets", "latin": "Megalaimidae"},
    "非洲拟鴷科": {"order": "啄木鸟目", "english": "African Barbets", "latin": "Lybiidae"},
    "美洲拟鴷科": {"order": "啄木鸟目", "english": "New World Barbets", "latin": "Capitonidae"},
    "巨嘴鸟科": {"order": "啄木鸟目", "english": "Toucans", "latin": "Ramphastidae"},
    "啄木鸟科": {"order": "啄木鸟目", "english": "Woodpeckers", "latin": "Picidae"},
    
    # 隼形目 Falconiformes
    "隼科": {"order": "隼形目", "english": "Falcons", "latin": "Falconidae"},
    
    # 雀形目 Passeriformes (按IOC 14.1标准补全)
    # 阔嘴鸟亚目 Eurylaimi
    "阔嘴鸟科": {"order": "雀形目", "english": "Broadbills", "latin": "Eurylaimidae"},
    "丝冠鸟科": {"order": "雀形目", "english": "Sapayoa", "latin": "Sapayoidae"},
    
    # 霸鹟亚目 Tyranni
    "八色鸫科": {"order": "雀形目", "english": "Pittas", "latin": "Pittidae"},
    "裸眉鸫科": {"order": "雀形目", "english": "Asities", "latin": "Philepittidae"},
    "窜鸟科": {"order": "雀形目", "english": "Tapaculos", "latin": "Rhinocryptidae"},
    "灶鸟科": {"order": "雀形目", "english": "Ovenbirds", "latin": "Furnariidae"},
    "蚁鸟科": {"order": "雀形目", "english": "Antbirds", "latin": "Thamnophilidae"},
    "蚁鵙科": {"order": "雀形目", "english": "Antpittas", "latin": "Grallariidae"},
    "蚁鸫科": {"order": "雀形目", "english": "Antthrushes", "latin": "Formicariidae"},
    "砍林鸟科": {"order": "雀形目", "english": "Woodcreepers", "latin": "Dendrocolaptidae"},
    "霸鹟科": {"order": "雀形目", "english": "Tyrant Flycatchers", "latin": "Tyrannidae"},
    "伞鸟科": {"order": "雀形目", "english": "Cotingas", "latin": "Cotingidae"},
    "侏儒霸鹟科": {"order": "雀形目", "english": "Mionectidae", "latin": "Mionectidae"},
    "娇鹟科": {"order": "雀形目", "english": "Tityras", "latin": "Tityridae"},
    "连雀科": {"order": "雀形目", "english": "Pipridae", "latin": "Pipridae"},
    
    # 鸣禽亚目 Passeri
    # 澳洲鸣禽类群
    "琴鸟科": {"order": "雀形目", "english": "Lyrebirds", "latin": "Menuridae"},
    "细尾鹩莺科": {"order": "雀形目", "english": "Scrubwrens", "latin": "Acanthizidae"},
    "澳洲鹟科": {"order": "雀形目", "english": "Australasian Robins", "latin": "Petroicidae"},
    "澳洲鸦科": {"order": "雀形目", "english": "Australasian Magpies", "latin": "Artamidae"},
    "钟鹊科": {"order": "雀形目", "english": "Bellmagpies", "latin": "Cracticidae"},
    "园丁鸟科": {"order": "雀形目", "english": "Bowerbirds", "latin": "Ptilonorhynchidae"},
    "极乐鸟科": {"order": "雀形目", "english": "Birds-of-paradise", "latin": "Paradisaeidae"},
    
    # 核心鸣禽类群
    "伯劳科": {"order": "雀形目", "english": "Shrikes", "latin": "Laniidae"},
    "钩嘴鹎科": {"order": "雀形目", "english": "Vangas", "latin": "Vangidae"},
    "鸦科": {"order": "雀形目", "english": "Crows, Jays", "latin": "Corvidae"},
    "山雀科": {"order": "雀形目", "english": "Tits", "latin": "Paridae"},
    "攀雀科": {"order": "雀形目", "english": "Penduline Tits", "latin": "Remizidae"},
    "百灵科": {"order": "雀形目", "english": "Larks", "latin": "Alaudidae"},
    "燕科": {"order": "雀形目", "english": "Swallows", "latin": "Hirundinidae"},
    "长尾山雀科": {"order": "雀形目", "english": "Long-tailed Tits", "latin": "Aegithalidae"},
    "鹎科": {"order": "雀形目", "english": "Bulbuls", "latin": "Pycnonotidae"},
    "柳莺科": {"order": "雀形目", "english": "Leaf Warblers", "latin": "Phylloscopidae"},
    "苇莺科": {"order": "雀形目", "english": "Reed Warblers", "latin": "Acrocephalidae"},
    "蝗莺科": {"order": "雀形目", "english": "Grassbirds", "latin": "Locustellidae"},
    "扇尾莺科": {"order": "雀形目", "english": "Cisticolas", "latin": "Cisticolidae"},
    "绣眼鸟科": {"order": "雀形目", "english": "White-eyes", "latin": "Zosteropidae"},
    "噪鹛科": {"order": "雀形目", "english": "Laughingthrushes", "latin": "Leiothrichidae"},
    "幽鹛科": {"order": "雀形目", "english": "Tree-babblers", "latin": "Timaliidae"},
    "鸫科": {"order": "雀形目", "english": "Thrushes", "latin": "Turdidae"},
    "鹟科": {"order": "雀形目", "english": "Old World Flycatchers", "latin": "Muscicapidae"},
    "太阳鸟科": {"order": "雀形目", "english": "Sunbirds", "latin": "Nectariniidae"},
    "啄花鸟科": {"order": "雀形目", "english": "Flowerpeckers", "latin": "Dicaeidae"},
    "雀科": {"order": "雀形目", "english": "True Sparrows", "latin": "Passeridae"},
    "织雀科": {"order": "雀形目", "english": "Weavers", "latin": "Ploceidae"},
    "梅花雀科": {"order": "雀形目", "english": "Estrildid Finches", "latin": "Estrildidae"},
    "维达雀科": {"order": "雀形目", "english": "Indigobirds", "latin": "Viduidae"},
    "鹡鸰科": {"order": "雀形目", "english": "Wagtails, Pipits", "latin": "Motacillidae"},
    "燕雀科": {"order": "雀形目", "english": "Finches", "latin": "Fringillidae"},
    "雀鹀科": {"order": "雀形目", "english": "New World Sparrows", "latin": "Passerellidae"},
    "鹀科": {"order": "雀形目", "english": "Old World Buntings", "latin": "Emberizidae"},
    "森莺科": {"order": "雀形目", "english": "Wood-warblers", "latin": "Parulidae"},
    "拟黄鹂科": {"order": "雀形目", "english": "Icterids", "latin": "Icteridae"},
    "唐纳雀科": {"order": "雀形目", "english": "Tanagers", "latin": "Thraupidae"},
    "红雀科": {"order": "雀形目", "english": "Cardinals", "latin": "Cardinalidae"},
    "椋鸟科": {"order": "雀形目", "english": "Starlings", "latin": "Sturnidae"},
    "嘲鸫科": {"order": "雀形目", "english": "Mockingbirds", "latin": "Mimidae"},
    "河乌科": {"order": "雀形目", "english": "Dippers", "latin": "Cinclidae"},
    "鹪鹩科": {"order": "雀形目", "english": "Wrens", "latin": "Troglodytidae"},
    "䴓科": {"order": "雀形目", "english": "Nuthatches", "latin": "Sittidae"},
    "旋木雀科": {"order": "雀形目", "english": "Treecreepers", "latin": "Certhiidae"},
    "山椒鸟科": {"order": "雀形目", "english": "Minivets", "latin": "Campephagidae"},
    "鹪莺科": {"order": "雀形目", "english": "Prinias", "latin": "Cisticolidae"},
    "鸦雀科": {"order": "雀形目", "english": "Parrotbills", "latin": "Paradoxornithidae"},
    "裸鼻雀科": {"order": "雀形目", "english": "Conebills", "latin": "Conirostridae"},
    "黄鹂科": {"order": "雀形目", "english": "Old World Orioles", "latin": "Oriolidae"},
    "卷尾科": {"order": "雀形目", "english": "Drongos", "latin": "Dicruridae"},
    "王鹟科": {"order": "雀形目", "english": "Monarch Flycatchers", "latin": "Monarchidae"},
}

# 国家重点保护鸟类名录 (基于2021年版)
# 国家一级保护鸟类 (共37种，按科分类)
NATIONAL_FIRST_CLASS_BIRDS = {
    # 信天翁科 (1种)
    "短尾信天翁",
    
    # 军舰鸟科 (1种)
    "白腹军舰鸟",
    
    # 鹳科 (2种)
    "白鹳", "黑鹳",
    
    # 鹮科 (1种)
    "朱鹮",
    
    # 鸭科 (1种)
    "中华秋沙鸭",
    
    # 鹰科 (7种)
    "金雕", "白肩雕", "玉带海雕", "白尾海雕", "虎头海雕", "拟兀鹫", "胡兀鹫",
    
    # 松鸡科 (2种)
    "细嘴松鸡", "斑尾榛鸡",
    
    # 雉科 (15种)
    "雉鹑", "四川山鹧鸪", "海南山鹧鸪", "黑头角雉", "红胸角雉", "灰腹角雉", 
    "黄腹角雉", "绿尾虹雉", "白尾梢虹雉", "棕尾虹雉", "褐马鸡", "蓝鹇", 
    "黑颈长尾雉", "白颈长尾雉", "黑长尾雉", "孔雀雉", "绿孔雀",
    
    # 鹤科 (5种)
    "黑颈鹤", "白头鹤", "丹顶鹤", "白鹤", "赤颈鹤",
    
    # 鸨科 (1种)
    "大鸨",
    
    # 鸥科 (1种)
    "遗鸥",
}

# 国家二级保护鸟类 (基于2021年版，共74种，按科分类)
NATIONAL_SECOND_CLASS_BIRDS = {
    # 鸊鷉科 (2种)
    "角鸊鷉", "赤颈鸊鷉",
    
    # 鹈鹕科 (所有种)
    "白鹈鹕", "卷羽鹈鹕", "褐鹈鹕", "斑嘴鹈鹕",
    
    # 鲣鸟科 (所有种)
    "北鲣鸟", "蓝脸鲣鸟", "褐鲣鸟", "红脚鲣鸟",
    
    # 鸬鹚科 (2种)
    "海鸬鹚", "黑颈鸬鹚",
    
    # 鹭科 (4种)
    "黄嘴白鹭", "岩鹭", "海南虎斑鳽", "小苇鳽",
    
    # 鹳科 (1种)
    "彩鹳",
    
    # 鹮科 (5种)
    "白鹮", "黑鹮", "彩鹮", "白琵鹭", "黑脸琵鹭",
    
    # 鸭科 (6种)
    "红胸黑雁", "白额雁", "大天鹅", "小天鹅", "疣鼻天鹅", "鸳鸯",
    
    # 鹰科 (其他种类)
    "苍鹰", "雀鹰", "松雀鹰", "赤腹鹰", "日本松雀鹰", "褐冠鹃隼", "凤头蜂鹰",
    "黑冠鹃隼", "蛇雕", "白腹海雕", "玉带海雕", "白尾海雕", "虎头海雕", "秃鹫",
    "高山兀鹫", "黑兀鹫", "白背兀鹫", "胡兀鹫", "拟兀鹫", "白腹鹞", "白头鹞",
    "鹊鹞", "乌灰鹞", "草原鹞", "白尾鹞", "鹗",
    
    # 隼科 (所有种)
    "猎隼", "矛隼", "游隼", "燕隼", "灰背隼", "红隼", "红脚隼", "阿穆尔隼",
    
    # 松鸡科 (5种)
    "黑琴鸡", "柳雷鸟", "岩雷鸟", "镰翅鸟", "花尾榛鸡",
    
    # 雉科 (13种)
    "暗腹雪鸡", "淡腹雪鸡", "藏雪鸡", "阿尔泰雪鸡", "血雉", "红腹角雉",
    "藏马鸡", "蓝马鸡", "黑鹇", "白鹇", "原鸡", "勺鸡", "白冠长尾雉",
    "红腹锦鸡", "白腹锦鸡",
    
    # 鹤科 (4种)
    "灰鹤", "沙丘鹤", "白枕鹤", "蓑羽鹤",
    
    # 秧鸡科 (4种)
    "长脚秧鸡", "姬田鸡", "棕背田鸡", "花田鸡",
    
    # 雉鴴科 (1种)
    "铜翅水雉",
    
    # 鹬科 (2种)
    "小勺鹬", "小青脚鹬",
    
    # 鸥科 (1种)
    "黑嘴端凤头燕鸥",
    
    # 鸮形目 (所有种)
    "雕鸮", "林雕鸮", "毛腿鱼鸮", "褐鱼鸮", "黄嘴角鸮", "雪鸮", "纵纹腹小鸮",
    "花头鸺鹠", "领鸺鹠", "斑头鸺鹠", "长耳鸮", "短耳鸮", "草鸮",
    
    # 夜鹰目 (1种)
    "蓝翅八色鸫",
    
    # 雨燕目 (1种)
    "金丝燕",
    
    # 佛法僧目 (1种)
    "蓝耳翠鸟",
    
    # 犀鸟目 (1种)
    "双角犀鸟",
    
    # 啄木鸟目 (1种)
    "白腹黑啄木鸟",
    
    # 雀形目 (部分种)
    "黄胸鹀", "栗鹀", "小鹀", "白眉鹀", "灰头鹀", "戈氏岩鹀", "三道眉草鹀",
    "中华攀雀", "火冠雀", "褐翅雪雀", "白翅雪雀", "雪雀", "黑头金翅雀",
}

# 三有保护动物 (有益的或者有重要经济、科学研究价值的陆生野生动物)
THREE_BENEFICIAL_BIRDS = {
    # 雀形目 (部分)
    "百灵", "角百灵", "凤头百灵", "小云雀", "云雀", "蒙古百灵",
    "短趾百灵", "歌百灵", "白翅百灵", "黑百灵", "沙百灵", "漠百灵",
    "二斑百灵", "亚洲短趾百灵", "长嘴百灵", "厚嘴百灵", "栗耳短脚鹎",
    "白头鹎", "红耳鹎", "栗背短脚鹎", "黄臀鹎", "白喉红臀鹎",
    "绿翅短脚鹎", "黑短脚鹎", "黑头鹎", "黄绿鹎", "纹胸鹎",
    "栗耳鹎", "黑冠鹎", "红嘴鹎", "黄鹎", "白喉鹎", "褐耳鹎",
    "灰眼鹎", "橙腹叶鹎", "金额叶鹎", "黄腹冠鹎", "黑头冠鹎",
    "栗头鹎", "黑喉鹎", "白颊鹎",
}

# 三有保护动物 (有重要生态、科学、社会价值的陆生野生动物)
# 这里只列出部分常见的鸟类，实际名录包含1028种鸟类
SANYU_PROTECTED_BIRDS = {
    # 大部分常见鸟类都属于三有保护动物
    "麻雀", "喜鹊", "乌鸦", "燕子", "啄木鸟", "猫头鹰", "鸽子", "鸭子",
    "鹅", "鸡", "鹌鹑", "野鸡", "斑鸠", "布谷鸟", "黄鹂", "画眉",
    "八哥", "椋鸟", "鹩哥", "相思鸟", "金丝雀", "文鸟", "十姐妹",
    "珍珠鸟", "虎皮鹦鹉", "牡丹鹦鹉", "玄凤鹦鹉", "鹦鹉", "鹭鸶",
    "白鹭", "苍鹭", "夜鹭", "池鹭", "牛背鹭", "大白鹭", "中白鹭",
    "小白鹭", "黄嘴白鹭", "岩鹭", "绿鹭", "栗苇鳽", "黄苇鳽",
    "紫鹭", "草鹭", "大麻鳽", "普通鸬鹚", "海鸬鹚", "暗绿绣眼鸟",
    "红胁绣眼鸟", "灰腹绣眼鸟", "栗腹矶鸫", "蓝矶鸫", "白腹矶鸫",
    "红尾水鸲", "白顶溪鸲", "紫啸鸫", "橙头地鸫", "白眉地鸫",
    "长尾地鸫", "虎斑地鸫", "怀氏虎鸫", "白腹鸫", "赤胸鸫",
    "赤颈鸫", "黑胸鸫", "乌鸫", "白眉鸫", "红尾鸫", "棕背黑头鸫",
    "灰背鸫", "褐头鸫", "斑鸫", "宝兴歌鸫", "中华歌鸫", "田鸫",
    "白腹短翅鸫", "栗腹短翅鸫", "白喉短翅鸫", "锈脸钩嘴鹛",
    "棕颈钩嘴鹛", "黑脸噪鹛", "白颊噪鹛", "橙翅噪鹛", "黑喉噪鹛",
    "白点噪鹛", "眼纹噪鹛", "黑领噪鹛", "白胸噪鹛", "斑背噪鹛",
    "棕噪鹛", "红头噪鹛", "栗颈噪鹛", "红嘴相思鸟", "银耳相思鸟",
    "红胁蓝尾鸲", "蓝歌鸲", "小燕尾", "白腹蓝姬鹟", "白眉姬鹟",
    "乌鹟", "北灰鹟", "褐胸鹟", "红喉鹟", "红胸鹟", "棕胸蓝姬鹟",
    "海南蓝仙鹟", "白腹蓝仙鹟", "蓝仙鹟", "寿带", "紫寿带",
    "日本歌鸲", "歌鸲", "蓝点颏", "红点颏", "黑胸歌鸲", "白眉林鸲",
    "棕腹林鸲", "红尾歌鸲", "黑喉歌鸲", "白顶鵖", "栗头鵖",
    "强脚树莺", "黄腹树莺", "远东树莺", "棕脸鹟莺", "黄眉鹟莺",
    "灰脸鹟莺", "棕眉柳莺", "黄腰柳莺", "黄眉柳莺", "极北柳莺",
    "淡脚柳莺", "褐柳莺", "暗绿柳莺", "甘肃柳莺", "四川柳莺",
    "云南柳莺", "灰喉柳莺", "冕柳莺", "橙斑翅柳莺", "双斑绿柳莺",
    "比氏鹟莺", "峨眉鹟莺", "宽嘴鹟莺", "棕眉鹟莺", "黄眉鹟莺",
    "灰脸鹟莺", "方尾鹟莺", "长尾鹟莺", "短尾鹟莺", "栗头鹟莺",
    "金头扇尾莺", "棕扇尾莺", "黄腹扇尾莺", "灰扇尾莺", "山鹪莺",
    "强脚树莺", "黄腹树莺", "远东树莺", "日本树莺", "短翅树莺",
    "长尾缝叶莺", "黄腹缝叶莺", "棕脸缝叶莺", "纯色缝叶莺",
    "大苇莺", "东方大苇莺", "黑眉苇莺", "厚嘴苇莺", "钝翅苇莺",
    "稻田苇莺", "远东苇莺", "细纹苇莺", "布氏苇莺", "水蒲苇莺",
    "芦苇莺", "黄眉苇莺", "栗苇莺", "黑头苇莺", "东方苇莺",
    "短翅苇莺", "长嘴苇莺", "钝翅苇莺", "厚嘴苇莺", "黑眉苇莺",
    "大苇莺", "东方大苇莺", "芦苇莺", "水蒲苇莺", "布氏苇莺",
    "细纹苇莺", "远东苇莺", "稻田苇莺", "钝翅苇莺", "厚嘴苇莺",
    "黑眉苇莺", "东方大苇莺", "大苇莺",
}

# 中文名到科名的映射数据库
CHINESE_NAME_TO_FAMILY = {
    # 雁形目
    "黑天鹅": "鸭科", "鸳鸯": "鸭科", "绿头鸭": "鸭科", "赤麻鸭": "鸭科", "红头潜鸭": "鸭科",
    "斑嘴鸭": "鸭科", "灰雁": "鸭科",
    
    # 鸡形目
    "白鹇": "雉科",
    
    # 䴙䴘目
    "小䴙䴘": "䴙䴘科", "凤头䴙䴘": "䴙䴘科",
    
    # 鹈鹕目
    "苍鹭": "鹭科", "大白鹭": "鹭科", "中白鹭": "鹭科", "白鹭": "鹭科", "池鹭": "鹭科", 
    "牛背鹭": "鹭科", "夜鹭": "鹭科",
    
    # 鹰形目
    "高山兀鹫": "鹰科", "林雕": "鹰科", "黑鸢": "鹰科",
    
    # 鹤形目
    "黑水鸡": "秧鸡科", "白骨顶": "秧鸡科",
    
    # 鸻形目
    "须浮鸥": "鸥科", "棕头鸥": "鸥科", "红嘴鸥": "鸥科", "黑尾鸥": "鸥科",
    "林鹬": "丘鹬科", "红脚鹬": "丘鹬科",
    
    # 鸽形目
    "原鸽": "鸠鸽科", "山斑鸠": "鸠鸽科",
    
    # 犀鸟目
    "戴胜": "戴胜科",
    
    # 啄木鸟目
    "灰头绿啄木鸟": "啄木鸟科", "大斑啄木鸟": "啄木鸟科", "星头啄木鸟": "啄木鸟科",
    
    # 雀形目
    "乌鸫": "鸫科", "白头鹎": "鹎科", "金翅雀": "燕雀科", "喜鹊": "鸦科", "家燕": "燕科",
    "东方大苇莺": "苇莺科", "黑短脚鹎": "鹎科", "叉尾太阳鸟": "太阳鸟科", "栗背短脚鹎": "鹎科",
    "北红尾鸲": "鹟科", "橙腹叶鹎": "鹎科", "麻雀": "雀科", "绿翅短脚鹎": "鹎科",
    "橙翅噪鹛": "噪鹛科", "斑翅朱雀": "燕雀科", "大噪鹛": "噪鹛科", "白喉红尾鸲": "鹟科",
    "白腰雪雀": "雀科", "红嘴山鸦": "鸦科", "赭红尾鸲": "鹟科", "棕背黑头鸫": "鸫科",
    "普通朱雀": "燕雀科", "黄腹柳莺": "柳莺科", "白顶溪鸲": "鹟科", "白腰文鸟": "梅花雀科",
    "红耳鹎": "鹎科", "云雀": "百灵科", "小云雀": "百灵科", "白腹短翅鸫": "鸫科",
    "黄眉柳莺": "柳莺科", "红胁蓝尾鸲": "鹟科", "白眉姬鹟": "鹟科", "红嘴相思鸟": "噪鹛科",
    "白腹蓝姬鹟": "鹟科", "棕胸蓝姬鹟": "鹟科", "白腹蓝仙鹟": "鹟科", "蓝仙鹟": "鹟科",
    "寿带": "鹟科", "紫寿带": "鹟科", "红点颏": "鹟科", "蓝点颏": "鹟科", "歌鸲": "鹟科",
    "日本歌鸲": "鹟科", "黑胸歌鸲": "鹟科", "白眉林鸲": "鹟科", "棕腹林鸲": "鹟科",
    "红尾歌鸲": "鹟科", "黑喉歌鸲": "鹟科", "白顶鵖": "鹟科", "栗头鵖": "鹟科",
    "强脚树莺": "树莺科", "黄腹树莺": "树莺科", "远东树莺": "树莺科", "棕脸鹟莺": "鹟莺科",
    "黄眉鹟莺": "鹟莺科", "灰脸鹟莺": "鹟莺科", "棕眉柳莺": "柳莺科", "黄腰柳莺": "柳莺科",
    "极北柳莺": "柳莺科", "淡脚柳莺": "柳莺科", "褐柳莺": "柳莺科", "暗绿柳莺": "柳莺科",
    "甘肃柳莺": "柳莺科", "四川柳莺": "柳莺科", "云南柳莺": "柳莺科", "灰喉柳莺": "柳莺科",
    "冕柳莺": "柳莺科", "橙斑翅柳莺": "柳莺科", "双斑绿柳莺": "柳莺科", "比氏鹟莺": "鹟莺科",
    "峨眉鹟莺": "鹟莺科", "宽嘴鹟莺": "鹟莺科", "方尾鹟莺": "鹟莺科", "长尾鹟莺": "鹟莺科",
    "短尾鹟莺": "鹟莺科", "栗头鹟莺": "鹟莺科", "金头扇尾莺": "扇尾莺科", "棕扇尾莺": "扇尾莺科",
    "黄腹扇尾莺": "扇尾莺科", "灰扇尾莺": "扇尾莺科", "山鹪莺": "鹪莺科", "日本树莺": "树莺科",
    "短翅树莺": "树莺科", "长尾缝叶莺": "缝叶莺科", "黄腹缝叶莺": "缝叶莺科", "棕脸缝叶莺": "缝叶莺科",
    "纯色缝叶莺": "缝叶莺科", "大苇莺": "苇莺科", "东方大苇莺": "苇莺科", "黑眉苇莺": "苇莺科",
    "厚嘴苇莺": "苇莺科", "钝翅苇莺": "苇莺科", "稻田苇莺": "苇莺科", "远东苇莺": "苇莺科",
    "细纹苇莺": "苇莺科", "布氏苇莺": "苇莺科", "水蒲苇莺": "苇莺科", "芦苇莺": "苇莺科",
    "黄眉苇莺": "苇莺科", "栗苇莺": "苇莺科", "黑头苇莺": "苇莺科", "东方苇莺": "苇莺科",
    "短翅苇莺": "苇莺科", "长嘴苇莺": "苇莺科",
    "白腹矶鸫": "鸫科", "蓝矶鸫": "鸫科", "栗腹矶鸫": "鸫科", "红尾水鸲": "鹟科",
    "紫啸鸫": "鸫科", "橙头地鸫": "鸫科", "白眉地鸫": "鸫科", "长尾地鸫": "鸫科",
    "虎斑地鸫": "鸫科", "怀氏虎鸫": "鸫科", "白腹鸫": "鸫科", "赤胸鸫": "鸫科",
    "赤颈鸫": "鸫科", "黑胸鸫": "鸫科", "白眉鸫": "鸫科", "红尾鸫": "鸫科",
    "灰背鸫": "鸫科", "褐头鸫": "鸫科", "斑鸫": "鸫科", "宝兴歌鸫": "鸫科",
    "中华歌鸫": "鸫科", "田鸫": "鸫科", "栗腹短翅鸫": "鸫科", "白喉短翅鸫": "鸫科",
    "锈脸钩嘴鹛": "噪鹛科", "棕颈钩嘴鹛": "噪鹛科", "黑脸噪鹛": "噪鹛科", "白颊噪鹛": "噪鹛科",
    "黑喉噪鹛": "噪鹛科", "白点噪鹛": "噪鹛科", "眼纹噪鹛": "噪鹛科", "黑领噪鹛": "噪鹛科",
    "白胸噪鹛": "噪鹛科", "斑背噪鹛": "噪鹛科", "棕噪鹛": "噪鹛科", "红头噪鹛": "噪鹛科",
    "栗颈噪鹛": "噪鹛科", "银耳相思鸟": "噪鹛科", "小燕尾": "鹟科", "乌鹟": "鹟科",
    "北灰鹟": "鹟科", "褐胸鹟": "鹟科", "红喉鹟": "鹟科", "红胸鹟": "鹟科",
    "海南蓝仙鹟": "鹟科", "暗绿绣眼鸟": "绣眼鸟科", "红胁绣眼鸟": "绣眼鸟科", "灰腹绣眼鸟": "绣眼鸟科",
    
    # 新增的鸟类映射
    "八哥": "椋鸟科", "红头长尾山雀": "山雀科", "银喉长尾山雀": "山雀科", "蓝喉太阳鸟": "太阳鸟科",
    "普通翠鸟": "翠鸟科", "树鹨": "鹡鸰科", "鹊鸲": "鹟科", "渡鸦": "鸦科", "灰喜鹊": "鸦科",
    "灰树鹊": "鸦科", "黄喉鹀": "鹀科", "黑尾蜡嘴雀": "燕雀科", "华南斑胸钩嘴鹛": "噪鹛科",
    "画眉": "噪鹛科", "黑领椋鸟": "椋鸟科", "棕背伯劳": "伯劳科", "白鹡鸰": "鹡鸰科",
    "灰鹡鸰": "鹡鸰科", "黄鹡鸰": "鹡鸰科", "大山雀": "山雀科", "小灰山椒鸟": "山椒鸟科",
    "灰山椒鸟": "山椒鸟科", "灰喉山椒鸟": "山椒鸟科", "褐头山雀": "山雀科", "黄腹山鹪莺": "鹪莺科",
    "纯色山鹪莺": "鹪莺科", "东亚石䳭": "鹟科", "黑头䴓": "䴓科", "领雀嘴鹎": "鹎科",
    "丝光椋鸟": "椋鸟科", "棕头鸦雀": "鸦雀科",
}

def get_bird_protection_level(chinese_name, english_name=None, scientific_name=None):
    """
    获取鸟类的保护等级
    
    Args:
        chinese_name: 中文名
        english_name: 英文名 (可选)
        scientific_name: 学名 (可选)
    
    Returns:
        str: 保护等级 ("国家一级保护动物", "国家二级保护动物", "三有保护动物", "无保护等级")
    """
    # 检查是否为国家一级保护动物
    if chinese_name in NATIONAL_FIRST_CLASS_BIRDS:
        return "国家一级保护动物"
    
    # 检查是否为国家二级保护动物
    if chinese_name in NATIONAL_SECOND_CLASS_BIRDS:
        return "国家二级保护动物"
    
    # 检查是否为三有保护动物
    if chinese_name in SANYU_PROTECTED_BIRDS:
        return "三有保护动物"
    
    # 大部分鸟类都属于三有保护动物，如果不在前两个名录中，默认为三有
    return "三有保护动物"

def get_bird_taxonomy(chinese_name, family_name=None):
    """
    获取鸟类的分类学信息
    
    Args:
        chinese_name: 中文名
        family_name: 科名 (可选)
    
    Returns:
        dict: 包含目、科信息的字典
    """
    # 首先尝试从中文名映射中查找科名
    if chinese_name in CHINESE_NAME_TO_FAMILY:
        family_name = CHINESE_NAME_TO_FAMILY[chinese_name]
    
    # 如果有科名且在数据库中，返回对应信息
    if family_name and family_name in BIRD_FAMILY_INFO:
        family_info = BIRD_FAMILY_INFO[family_name]
        return {
            "order": family_info["order"],
            "family": family_name,
            "family_english": family_info["english"],
            "family_latin": family_info["latin"]
        }
    
    # 如果没有找到，返回未知
    return {
        "order": "未知目",
        "family": family_name or "未知科",
        "family_english": "Unknown Family",
        "family_latin": "Unknown"
    }

if __name__ == "__main__":
    # 测试函数
    print("测试保护等级查询:")
    test_birds = ["朱鹮", "金雕", "红隼", "麻雀", "喜鹊"]
    for bird in test_birds:
        level = get_bird_protection_level(bird)
        print(f"{bird}: {level}")
    
    print("\n测试分类学查询:")
    test_families = ["鸭科", "鹰科", "隼科", "雀科", "鸦科"]
    for family in test_families:
        taxonomy = get_bird_taxonomy("测试鸟", family)
        print(f"{family}: {taxonomy['order']} - {taxonomy['family']}")