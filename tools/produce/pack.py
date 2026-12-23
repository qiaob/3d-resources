"""生成 game/fruits 与 game/vegetables 的 GLB、meta.json、README.md。用法：python pack.py [id ...]"""
import sys,json,os,struct
from pathlib import Path
from build import make,camel,F,G
ROOT=Path(os.environ.get('REPO',Path(__file__).resolve().parents[2]))
S=dict(usda=('USDA《Nutritive Value of Foods》','https://www.canr.msu.edu/uploads/236/66640/hg72_2002.pdf'),fda=('FDA 生鲜蔬菜营养资料','https://www.fda.gov/food/food-labeling-nutrition/nutrition-information-raw-vegetables'),
uh=('USDA 分量数据（UH 转载）','https://www.uhhospitals.org/health-information/health-and-wellness-library/topic/vegetables-and-vegetable-products'),grape=('加州大学鲜食葡萄果粒研究','https://ccfruitandnuts.ucanr.edu/sites/default/files/2011-03/82015.pdf'),
cherry=('MDPI Horticulturae 樱桃样本','https://www.mdpi.com/2311-7524/11/11/1341/xml'),mango=('Specialty Produce：Ataulfo 芒果','https://www.specialtyproduce.com/produce/Ataulfo_Mangoes_5634.php'),blue=('高丛蓝莓品种研究','https://dergipark.org.tr/en/download/article-file/1164102'),
dragon=('Specialty Produce：火龙果','https://www.specialtyproduce.com/produce/Red_Dragon_Fruit_Pitaya_1439.php'),heal=('Healthline：热带水果','https://www.healthline.com/nutrition/exotic-nutritious-fruits'),pom=('Specialty Produce：石榴','https://www.specialtyproduce.com/produce/produce_1000.php'),
per=('Specialty Produce：富有柿','https://specialtyproduce.com/produce/fuyu_persimmons_9071.php'),avo=('OCL 期刊：四种牛油果','https://www.ocl-journal.org/articles/ocl/full_html/2021/01/ocl200126/T1.html'),dai=('Deep Green Permaculture：白萝卜','https://deepgreenpermaculture.com/2025/08/16/'),
egg=('Specialty Produce：长茄','https://specialtyproduce.com/produce/Thai_Long_Green_Eggplant_22940.php'),bit=('普渡大学亚洲蔬菜综述','https://webarchive.library.unt.edu/eot2008/20090115165455/http://www.hort.purdue.edu/newcrop/proceedings1996/V3-488.html'),
chi=('Specialty Produce：红卡宴辣椒','https://www.specialtyproduce.com/produce/Red_Cayenne_Chile_Peppers_9995.php'),gar=('USDA 大蒜分级标准','https://www.ams.usda.gov/node/5228'),gin=('Specialty Produce：嫩姜','https://specialtyproduce.com/produce/asian/root/ginger_young_3426.php'),
lot=('Specialty Produce：莲藕','https://specialtyproduce.com/produce/Lotus_Root_910.php'),bro=('Dimensions Guide：西兰花','https://www.dimensionsguide.com/?p=3698'),nap=('UC Davis 大白菜资料','https://postharvest.ucdavis.edu/produce-facts-sheets/napa-cabbage'),
pum=('Specialty Produce：派用南瓜','https://specialtyproduce.com/produce/pumpkins/sugar_pie_organic_2566.php'),shi=('Markon 香菇规格','https://resources.markon.com/product-catalog/21090'),
plum=('Specialty Produce：李子','https://www.specialtyproduce.com/produce/plum_4244.php'),
papaya=('Specialty Produce：青木瓜','https://www.specialtyproduce.com/produce/Green_Papayas_12259.php'),
mangos=('Specialty Produce：山竹','https://www.specialtyproduce.com/produce/mangosteen_4764.php'),
ramb=('Specialty Produce：红毛丹','https://www.specialtyproduce.com/produce/Rambutan_6744.php'),
longan=('UF/IFAS：龙眼','https://ask.ifas.ufl.edu/en/publication/MG049'),
uhf=('USDA 分量数据：水果（UH 转载）','https://www.uhhospitals.org/health-information/health-and-wellness-library/nutrition-facts/topic/fruits-and-fruit-juices'),
guava=('Specialty Produce：番石榴','https://www.specialtyproduce.com/produce/guavas/seedless_12835.php'),
jack=('Produce Market Guide：菠萝蜜','https://producemarketguide.com/produce/specialties/jackfruit'),
pomelo=('The Packer：柚子','https://www.thepacker.com/node/27126'),
cant=('Specialty Produce：网纹甜瓜','https://www.specialtyproduce.com/produce/melon/cantaloupe_788.php'),
honey=('Specialty Produce：蜜瓜','https://www.specialtyproduce.com/produce/melons/honeydew_1705.php'),
sugar=('UF/IFAS：番荔枝','https://ask.ifas.ufl.edu/en/publication/MG330'),
bay=('Specialty Produce：杨梅','https://www.specialtyproduce.com/produce/Waxberries_8460.php'),
medj=('Specialty Produce：椰枣 Medjool','https://www.specialtyproduce.com/produce/dates/medjool_1002.php'),
haw=('Wikipedia：山里红','https://en.wikipedia.org/wiki/Crataegus_pinnatifida'),
zuc=('Specialty Produce：西葫芦','https://www.specialtyproduce.com/produce/zucchini_13597.php'),
luf=('Specialty Produce：棱角丝瓜','https://www.specialtyproduce.com/produce/okra/chinese_678.php'),
kab=('Specialty Produce：栗南瓜','https://www.specialtyproduce.com/produce/Sunshine_Kabocha_Squash_9638.php'),
cel=('Specialty Produce：芹菜','https://www.specialtyproduce.com/produce/Celery_952.php'),
cau=('Specialty Produce：白花菜','https://www.specialtyproduce.com/produce/cauliflower/large/white_cauliflower_112.php'),
yam=('Specialty Produce：长山药','https://www.specialtyproduce.com/produce/Nagaimo_Root_23721.php'),
bam=('Specialty Produce：鲜竹笋','https://www.specialtyproduce.com/produce/Fresh_Bamboo_Shoots_371.php'),
eda=('Specialty Produce：毛豆','https://www.specialtyproduce.com/produce/Soybeans_15166.php'),
jal=('Specialty Produce：墨西哥青辣椒','https://www.specialtyproduce.com/produce/Green_Jalapeno_Chile_Peppers_811.php'),
cha=('Specialty Produce：佛手瓜','https://www.specialtyproduce.com/produce/squash/chayote/tropical_17881.php'),
koh=('Specialty Produce：苤蓝','https://www.specialtyproduce.com/produce/Green_Kohlrabi_7681.php'),
koy=('Specialty Produce：杏鲍菇','https://www.specialtyproduce.com/produce/oyster_5487.php'))
N='没有找到权威来源，按常见大小制作'
# id: 中文, 英文, 说明, 果实本体尺寸, 参考范围, 来源, 补充
D={'apple':('苹果','Apple','红苹果，带果梗和一片叶子','直径 7.0 cm，高 6.2 cm','中等大小直径 7.0 cm（2¾ 英寸）','usda',''),
'pear':('梨','Pear','西洋梨，带果梗和叶子','直径 6.4 cm，高 9.0 cm','中等大小直径 6.4 cm（2½ 英寸）','usda','高度没有找到来源，按常见比例'),
'orange':('橙子','Orange','甜橙，带果蒂和叶子','直径 6.7 cm，高 6.5 cm','中等大小直径 6.7 cm（2⅝ 英寸）','usda',''),
'lemon':('柠檬','Lemon','黄柠檬，横放','直径 5.4 cm，长 7.0 cm','中等大小直径 5.4 cm（2⅛ 英寸）','usda','长度没有找到来源，按常见比例'),
'banana':('香蕉','Banana','单根香蕉，自然弯曲','沿弧线长 19 cm，粗 3.5 cm','中等大小长 17.8–20 cm（7–7⅞ 英寸）','usda',''),
'strawberry':('草莓','Strawberry','带萼片和果梗的草莓','直径 3.2 cm，高 3.7 cm','中等大小直径 3.2 cm（1¼ 英寸）','usda',''),
'grapes':('葡萄','Grapes','一串紫葡萄，带叶子','果粒 1.8 × 1.8 cm，整串高 19.5 cm','4 克重的果粒约 1.8 × 1.8 cm','grape','整串长度没有找到来源，按常见大小'),
'watermelon':('西瓜','Watermelon','长椭圆形花皮西瓜，横放','长 38.1 cm，直径 19 cm','整瓜长 38.1 cm、直径 19 cm（15 × 7½ 英寸）','usda',''),
'pineapple':('菠萝','Pineapple','带冠芽的菠萝','果身直径 11.8 cm，高 18 cm；连叶高 29.7 cm',N,'',''),
'peach':('桃子','Peach','水蜜桃，带两片叶子','直径 6.4 cm，高 5.9 cm','中等大小直径 6.4 cm（2½ 英寸）','usda',''),
'cherry':('樱桃','Cherry','一对樱桃，带长梗和叶子','单颗直径 2.3 cm','中等大小横径 2.0–2.3 cm','cherry',''),
'mango':('芒果','Mango','黄芒果，横放','长 12 cm，宽 7.0 cm，厚 6.2 cm','长 7–16 cm','mango',''),
'kiwi':('猕猴桃','Kiwi','褐色带绒毛的猕猴桃，横放','长 6.6 cm，直径 5.1 cm',N,'',''),
'blueberry':('蓝莓','Blueberry','单颗蓝莓，带果萼','直径 1.6 cm，高 1.3 cm','果宽 1.42–2.04 cm','blue','实物很小，放进场景后注意别看漏'),
'dragon-fruit':('火龙果','Dragon Fruit','红皮火龙果，带绿尖鳞片','果身长 12 cm，直径 8 cm','长 10–15 cm','dragon',''),
'lychee':('荔枝','Lychee','单颗荔枝，带枝和叶','直径 3.3 cm，高 3.5 cm','直径 2–3.5 cm','heal',''),
'pomegranate':('石榴','Pomegranate','带花萼的红石榴','直径 10 cm，高 11.3 cm','直径 6–13 cm','pom',''),
'persimmon':('柿子','Persimmon','扁圆的甜柿，带四瓣柿蒂','直径 6.9 cm，高 4.5 cm','直径 5–7 cm','per',''),
'durian':('榴莲','Durian','带刺榴莲，竖放','含刺宽 15.3 cm，不含果柄高约 22 cm','最大约长 30 cm、宽 15 cm','heal',''),
'avocado':('牛油果','Avocado','哈斯牛油果，横放','长 9 cm，直径 6.2 cm','哈斯品种长 6.5–9 cm','avo',''),
'carrot':('胡萝卜','Carrot','带缨子的胡萝卜，横放','不含缨子长 17.8 cm，直径 3.2 cm','长 17.8 cm、直径 3.2 cm（7 × 1¼ 英寸）','fda',''),
'daikon':('白萝卜','Daikon','青头白萝卜，带叶，横放','不含叶长 35 cm，直径 6.6 cm','长 20–60 cm，直径 5–10 cm','dai',''),
'potato':('土豆','Potato','黄皮土豆，横放','长 12.1 cm，粗 5.8 cm','长 12.1 cm、粗 5.9 cm（4¾ × 2⅓ 英寸）','usda','来源是带皮烤土豆的规格'),
'sweet-potato':('红薯','Sweet Potato','红皮红薯，横放','长 12.7 cm，直径 5.2 cm','长 12.7 cm、直径 5.1 cm（5 × 2 英寸）','usda',''),
'tomato':('番茄','Tomato','红番茄，带绿萼','直径 6.6 cm，高 5.2 cm','中等大小直径 6.6 cm（2⅗ 英寸）','usda',''),
'eggplant':('茄子','Eggplant','紫色长茄，横放','沿弧线长 26 cm，直径 5 cm','长茄类长 25–30 cm，直径 4–5 cm','egg','来源是泰国长茄，作为长茄类参考'),
'cucumber':('黄瓜','Cucumber','带小刺的黄瓜，横放','沿弧线长 21 cm，直径 4 cm','整根长 21 cm（8¼ 英寸）','usda','直径没有找到来源，按常见比例'),
'bitter-melon':('苦瓜','Bitter Melon','浅绿长形苦瓜，横放','沿弧线长 30 cm，直径约 6 cm','长果型长 30–60 cm','bit','取长果型的下限'),
'bell-pepper':('彩椒','Bell Pepper','红色方椒，带绿柄','不含柄高 7.0 cm，直径 6.2 cm','高 7.0 cm、直径 6.4 cm（2¾ × 2½ 英寸）','usda',''),
'chili-pepper':('辣椒','Chili Pepper','红色尖椒，带柄，横放','沿弧线长 13 cm，直径 1.9 cm','长 10–15 cm，直径 1–3 cm','chi',''),
'onion':('洋葱','Onion','黄皮洋葱，带须根','直径 6.4 cm，连颈高 8 cm','中等大小直径 6.4 cm（2½ 英寸）','usda',''),
'garlic':('大蒜','Garlic','整头大蒜，带蒜梗','直径 5 cm，连梗高 6.4 cm','分级要求直径不小于 3.8 cm（1½ 英寸）','gar','来源只有下限，5 cm 按常见大小'),
'ginger':('生姜','Ginger','多分枝的姜块','长 10 cm，宽 8.2 cm','姜块长度可达 10 cm','gin','来源是嫩姜'),
'lotus-root':('莲藕','Lotus Root','两节莲藕，两端切面能看到藕孔，横放','每节长约 14 cm，直径 6.5 cm','每节长 10–20 cm，直径 5–10 cm','lot',''),
'broccoli':('西兰花','Broccoli','一整棵西兰花','花球直径 14 cm，高 16.4 cm','常见品种花球直径 10–20 cm','bro','来源不是权威机构，仅供参考'),
'napa-cabbage':('大白菜','Napa Cabbage','整棵大白菜，竖放','高 34.8 cm，直径 20.5 cm','高 30–50 cm，直径 20–35 cm','nap',''),
'cabbage':('圆白菜','Cabbage','带外叶的圆白菜','含外叶直径 16 cm，高 13 cm','叶球直径 14.6 cm（中）至 17.8 cm（大）','uh',''),
'corn':('玉米','Corn','半剥开苞叶的甜玉米，横放','玉米棒长 20 cm，直径 5.2 cm',N,'',''),
'pumpkin':('南瓜','Pumpkin','橙色小南瓜','直径 17.5 cm，不含柄高 12.3 cm','派用小南瓜直径 15–18 cm','pum',''),
'shiitake':('香菇','Shiitake','单朵香菇，菌盖底面有菌褶','菌盖直径 5.5 cm，总高 4.5 cm','大号菌盖直径 4.4–6.4 cm（1¾–2½ 英寸）','shi',''),
'plum':('李子', 'Plum', '带白霜的紫红李子', '直径 5.0 cm，高 5.0 cm', '直径 2–7 cm', 'plum', ''),
'apricot':('杏', 'Apricot', '带红晕的黄杏，有两片叶子', '直径 4.5 cm，高 4.3 cm', N, '', ''),
'fig':('无花果', 'Fig', '紫皮无花果', '直径 5.6 cm，不含果柄高 6.7 cm', '中等大小直径 5.7 cm（2¼ 英寸）', 'uhf', ''),
'papaya':('木瓜', 'Papaya', '半黄半绿的番木瓜，横放', '长 20 cm，直径 10.5 cm', '长 15–45 cm，宽 10–30 cm', 'papaya', '来源是青木瓜，取较小的常见个头'),
'coconut':('椰子', 'Coconut', '去掉外皮的褐色老椰子，带三个芽眼', '直径 11.4 cm，高 12.5 cm', N, '', ''),
'passion-fruit':('百香果', 'Passion Fruit', '紫皮百香果', '直径 6.2 cm，高 6.5 cm', N, '', ''),
'mangosteen':('山竹', 'Mangosteen', '带果蒂的山竹', '直径 6.2 cm，不含果蒂高 5.4 cm', '直径 5–7 cm', 'mangos', ''),
'rambutan':('红毛丹', 'Rambutan', '带软刺的红毛丹', '不含软刺直径 4.0 cm，高 4.5 cm', '直径 3–5 cm', 'ramb', ''),
'longan':('龙眼', 'Longan', '三颗一串的龙眼，带枝和叶', '单颗直径 2.6 cm', '直径 2.2–3.6 cm', 'longan', ''),
'loquat':('枇杷', 'Loquat', '三颗一串的枇杷，带两片长叶', '单颗直径 3.5 cm，高 4.5 cm', N, '', ''),
'starfruit':('杨桃', 'Starfruit', '五棱黄杨桃，横放', '长 9.2 cm，直径 5.6 cm', '中等大小长 9.2 cm（3⅝ 英寸）', 'uhf', ''),
'guava':('番石榴', 'Guava', '浅绿番石榴，带一片叶子', '直径 6.8 cm，高 7.9 cm', '长 5–10 cm', 'guava', ''),
'jackfruit':('菠萝蜜', 'Jackfruit', '带短刺的菠萝蜜，横放', '含刺长约 62 cm，直径 32.7 cm', '常见约长 91 cm、宽 46 cm', 'jack', '为了方便摆放，做的是偏小的个头'),
'lime':('青柠', 'Lime', '青柠，横放', '直径 5.0 cm，长 5.6 cm', N, '', ''),
'grapefruit':('西柚', 'Grapefruit', '带红晕的西柚', '直径 11.0 cm，高 9.7 cm', N, '', ''),
'pomelo':('柚子', 'Pomelo', '梨形柚子，带两片叶子', '直径 16.2 cm，高 16.5 cm', '直径 12.7–25.4 cm（5–10 英寸）', 'pomelo', ''),
'mandarin':('橘子', 'Mandarin', '扁圆的橘子，带两片叶子', '直径 6.0 cm，高 4.8 cm', '中等大小直径 6.0 cm（2⅜ 英寸）', 'usda', ''),
'kumquat':('金桔', 'Kumquat', '一对椭圆金桔，带枝和叶', '单颗直径 2.5 cm，长 3.8 cm', N, '', ''),
'cantaloupe':('网纹瓜', 'Cantaloupe', '带网纹和纵沟的甜瓜', '直径 17.2 cm，不含瓜蒂高 17.6 cm', '长 15–25 cm', 'cant', ''),
'honeydew':('蜜瓜', 'Honeydew', '光皮白绿色蜜瓜', '直径 16.8 cm，不含瓜蒂高 18.0 cm', '直径 15–22 cm', 'honey', ''),
'raspberry':('树莓', 'Raspberry', '单颗红树莓，带萼片', '直径 2.2 cm，高 2.2 cm', N, '', '实物很小，放进场景后注意别看漏'),
'blackberry':('黑莓', 'Blackberry', '单颗黑莓，带萼片', '直径 2.3 cm，高 2.5 cm', N, '', '实物很小，放进场景后注意别看漏'),
'mulberry':('桑葚', 'Mulberry', '单颗桑葚，带果柄和一片叶子', '长 2.8 cm，直径 1.4 cm', N, '', '实物很小，放进场景后注意别看漏'),
'cranberry':('蔓越莓', 'Cranberry', '三颗一串的蔓越莓', '单颗直径 1.6 cm，高 1.8 cm', N, '', '实物很小，放进场景后注意别看漏'),
'goldenberry':('灯笼果', 'Goldenberry', '翻开干萼片的灯笼果', '果子直径 1.9 cm', N, '', '实物很小，放进场景后注意别看漏'),
'jujube':('冬枣', 'Jujube', '一对半红半青的冬枣，带枝和叶', '单颗直径 3.0 cm，高 3.6 cm', N, '', ''),
'hawthorn':('山楂', 'Hawthorn', '三颗一串的山楂，表面有浅色斑点', '单颗直径 2.5 cm，高 2.1 cm', '大果品种直径约 3.8 cm', 'haw', '做的是中等个头'),
'sugar-apple':('番荔枝', 'Sugar Apple', '表面有鳞状凸起的番荔枝', '直径 8.7 cm，不含果柄高 8.0 cm', '直径 5.1–12.7 cm', 'sugar', ''),
'bayberry':('杨梅', 'Bayberry', '带细密肉柱的杨梅', '直径 2.6 cm', '直径 1–3 cm', 'bay', ''),
'date':('椰枣', 'Date', '带皱纹的椰枣，横放', '长 5.0 cm，直径 2.6 cm', '长 5–7.6 cm，直径约 2.5 cm', 'medj', ''),
'zucchini':('西葫芦', 'Zucchini', '深绿带浅斑的西葫芦，横放', '不含瓜蒂长 18 cm，直径 4.5 cm', '最长 20 cm，约 15 cm 时最好吃', 'zuc', ''),
'winter-melon':('冬瓜', 'Winter Melon', '带白霜的小冬瓜，横放', '长 36 cm，直径 20.2 cm', N, '', ''),
'luffa':('丝瓜', 'Luffa', '有棱丝瓜，横放', '不含瓜蒂长 35 cm，直径 5.4 cm', '长 30–40 cm，直径 5–7 cm', 'luf', ''),
'kabocha':('贝贝南瓜', 'Kabocha', '深绿带浅条纹的栗南瓜', '直径 16.9 cm，不含瓜蒂高 11.5 cm', '宽约 18 cm，高约 13 cm', 'kab', '来源是同类的栗南瓜，市售贝贝南瓜通常更小'),
'okra':('秋葵', 'Okra', '五棱秋葵，横放', '不含果柄长 9 cm，直径 1.9 cm', N, '', ''),
'asparagus':('芦笋', 'Asparagus', '三根一把的绿芦笋，横放', '单根长 20 cm，直径 1.3 cm', '大号长 18.4–21.6 cm（7¼–8½ 英寸）', 'uh', ''),
'celery':('芹菜', 'Celery', '整棵西芹，带叶，竖放', '高 48.5 cm，茎部直径约 9 cm', '长 46–61 cm', 'cel', ''),
'spinach':('菠菜', 'Spinach', '带红根的整棵菠菜，竖放', '高 25 cm，叶展 30.7 cm', N, '', ''),
'lettuce':('生菜', 'Lettuce', '叶边带皱的整棵生菜', '直径 24.4 cm，高 15.9 cm', N, '', ''),
'bok-choy':('上海青', 'Bok Choy', '整棵上海青，竖放', '高 18.9 cm，叶展 14.7 cm', N, '', ''),
'cauliflower':('花菜', 'Cauliflower', '外叶半包的白花菜', '花球直径约 15.8 cm，含外叶 18.9 cm', '花球直径 15–30 cm', 'cau', ''),
'brussels-sprout':('抱子甘蓝', 'Brussels Sprout', '单颗抱子甘蓝', '直径 3.5 cm，高 3.8 cm', N, '', ''),
'artichoke':('洋蓟', 'Artichoke', '带一段茎的洋蓟，竖放', '直径 8.9 cm，连茎高 14.7 cm', N, '', ''),
'beetroot':('甜菜根', 'Beetroot', '带叶带根须的甜菜根，竖放', '块根直径 7.0 cm，连叶高 27.6 cm', N, '', ''),
'radish':('樱桃萝卜', 'Radish', '带叶的小红萝卜，竖放', '块根直径 2.2 cm，连叶高 12.2 cm', '直径 1.9–2.5 cm（¾–1 英寸）', 'usda', ''),
'taro':('芋头', 'Taro', '带环纹和须根的芋头，横放', '长 8.3 cm，直径 5.9 cm', N, '', ''),
'yam':('山药', 'Yam', '带须根的长山药，横放', '长 60 cm，直径约 5 cm', '长 50–80 cm，直径 4–6 cm', 'yam', ''),
'bamboo-shoot':('竹笋', 'Bamboo Shoot', '带笋壳的竹笋，竖放', '底部直径 7.5 cm，高 22 cm', '直径 2–18 cm', 'bam', '高度没有找到来源，按常见比例'),
'scallion':('大葱', 'Scallion', '带须根和绿叶的大葱，横放', '全长 62.7 cm，葱白直径 2.7 cm', N, '', ''),
'shallot':('红葱头', 'Shallot', '一大一小两颗红葱头', '大的直径 3.4 cm，高 5.4 cm', N, '', ''),
'green-bean':('四季豆', 'Green Bean', '三根四季豆，横放', '单根长 13.5 cm，直径 0.9 cm', N, '', ''),
'pea':('豌豆', 'Pea', '剥开的豌豆荚，露出八颗豆子，横放', '豆荚长 8.5 cm，宽 1.6 cm', N, '', ''),
'edamame':('毛豆', 'Edamame', '两个毛豆荚，横放', '单荚长 6 cm', '豆荚长 3–8 cm', 'eda', ''),
'jalapeno':('墨西哥青辣椒', 'Jalapeno', '短粗的青辣椒，横放', '不含柄长 7.5 cm，直径 2.9 cm', '长 5–15 cm，直径 2–5 cm', 'jal', ''),
'chayote':('佛手瓜', 'Chayote', '梨形佛手瓜，横放', '长 13 cm，直径 8.5 cm', '长 10–20 cm', 'cha', ''),
'kohlrabi':('苤蓝', 'Kohlrabi', '带叶的绿苤蓝', '球茎直径 8.1 cm，高 7.6 cm', '直径 7–10 cm', 'koh', ''),
'button-mushroom':('口蘑', 'Button Mushroom', '单朵白口蘑', '菌盖直径 4.0 cm，总高 3.8 cm', N, '', ''),
'king-oyster-mushroom':('杏鲍菇', 'King Oyster Mushroom', '单根杏鲍菇，横放', '长 15.3 cm，菌柄直径 4.1 cm', '菌柄最长 20 cm、直径 5 cm', 'koy', ''),
'enoki':('金针菇', 'Enoki', '一把金针菇，竖放', '高 12.8 cm，伞面展开 6.1 cm', N, '', ''),
'water-chestnut':('荸荠', 'Water Chestnut', '带芽的荸荠', '直径 4.0 cm，不含芽高 2.5 cm', N, '', '')}
LAY={'lemon','banana','watermelon','mango','kiwi','avocado','carrot','daikon','potato','sweet-potato','eggplant','cucumber','bitter-melon','chili-pepper','ginger','lotus-root','corn',
'papaya','starfruit','jackfruit','lime','date','zucchini','winter-melon','luffa','okra','asparagus','taro','yam','scallion','green-bean','pea','edamame','jalapeno','chayote','king-oyster-mushroom'}
def hulls(p):
    """碰撞体文件的凸包数和面数；先运行 collision.py"""
    b=p.read_bytes(); j=json.loads(b[20:20+struct.unpack('<I',b[12:16])[0]]); return len(j['meshes']),sum(j['accessors'][m['primitives'][0]['indices']]['count']//3 for m in j['meshes'])
if __name__=='__main__':
    for i in sys.argv[1:] or D:
        zh,en,desc,main,ref,src,note=D[i]; veg=i in G; t='vegetables' if veg else 'fruits'; d=ROOT/'game'/t/i; (d/'model').mkdir(parents=True,exist_ok=True); a,b=make(i); n=camel(i); (d/'model'/f'{n}.glb').write_bytes(b)
        nh,nt=hulls(d/'model'/f'{n}_Collision.glb'); w,h,z=a.dims; full=f'宽 {w:.1f} × 高 {h:.1f} × 深 {z:.1f} cm'; s=S.get(src); refmd=(f'{ref}，见 [{s[0]}]({s[1]})' if s else ref)+(f'。{note}' if note else '')
        (d/'meta.json').write_text(json.dumps(dict(name=f'{zh} {en}',summary=f'{desc}，按真实尺寸制作',platforms=['手机','电脑','网页'],styles=['卡通渲染'],themes=['食物','蔬菜' if veg else '水果'],status='可用，未在引擎实测',license='MIT',cover=f'preview/thumbs/{i}.jpg',backdrop='#f1dcc0',specs={'本体尺寸':main,'整体尺寸':full,'参考范围':ref,'碰撞体':f'{nh} 个凸包'},models=[dict(id=i,name=zh,file=f'model/{n}.glb',note='',orbit='-30deg 70deg auto')]),ensure_ascii=False,indent=2)+'\n','utf8')
        (d/'README.md').write_text(f'''# {zh} {en}

{desc}。

![预览](preview/thumbs/{i}.jpg)

## 规格

| 项目 | 数值 |
|---|---|
| 本体尺寸 | {main} |
| 整体尺寸 | {full} |
| 参考范围 | {refmd} |
| 三角面 | {a.tris*2:,}（模型和描边各 {a.tris:,}） |
| 材质数 / 贴图尺寸 | 2 个 / 1024 × 1024，已内嵌 |
| 碰撞体 | {nh} 个凸包，{nt} 面，在 `{n}_Collision` 里 |
| 骨骼 / 动作 | 无，静态模型 |
| 原点 | 底面中心，放在地面或桌面上即可 |
| 单位和朝向 | 米，Y 轴朝上{'，长轴沿 X' if i in LAY else ''} |
| 已测试的引擎 | 无 |

## 导入

`model/` 里有 GLB 和 FBX，内容相同，选一个用即可。

碰撞体是单独的文件 `{n}_Collision`，坐标和模型对齐，放在同一位置、不要显示。Unity 里给每个 `COL_` 节点加 MeshCollider 并勾选 Convex。

描边是单独的网格 `{n}_Outline`，需要保持背面剔除；不想要描边，隐藏它就行。

## 来源

原创，由 [`tools/produce/`](../../../tools/produce) 里的脚本生成。

## 许可

[MIT](../../../LICENSE)。
''','utf8'); print(t,i,full,a.tris*2,flush=True)
