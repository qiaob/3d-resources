"""生成 game/fruits 与 game/vegetables 的 GLB、meta.json、README.md。用法：python pack.py [id ...]"""
import sys,json,os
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
pum=('Specialty Produce：派用南瓜','https://specialtyproduce.com/produce/pumpkins/sugar_pie_organic_2566.php'),shi=('Markon 香菇规格','https://resources.markon.com/product-catalog/21090'))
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
'shiitake':('香菇','Shiitake','单朵香菇，菌盖底面有菌褶','菌盖直径 5.5 cm，总高 4.5 cm','大号菌盖直径 4.4–6.4 cm（1¾–2½ 英寸）','shi','')}
LAY={'lemon','banana','watermelon','mango','kiwi','avocado','carrot','daikon','potato','sweet-potato','eggplant','cucumber','bitter-melon','chili-pepper','ginger','lotus-root','corn'}
if __name__=='__main__':
    for i in sys.argv[1:] or D:
        zh,en,desc,main,ref,src,note=D[i]; veg=i in G; t='vegetables' if veg else 'fruits'; d=ROOT/'game'/t/i; (d/'model').mkdir(parents=True,exist_ok=True); a,b=make(i); n=camel(i); (d/'model'/f'{n}.glb').write_bytes(b)
        w,h,z=a.dims; full=f'宽 {w:.1f} × 高 {h:.1f} × 深 {z:.1f} cm'; s=S.get(src); refmd=(f'{ref}，见 [{s[0]}]({s[1]})' if s else ref)+(f'。{note}' if note else '')
        (d/'meta.json').write_text(json.dumps(dict(name=f'{zh} {en}',summary=f'{desc}，按真实尺寸制作',platforms=['手机','电脑','网页'],styles=['卡通渲染'],themes=['食物','蔬菜' if veg else '水果'],status='可用，未在引擎实测',license='MIT',cover=f'preview/thumbs/{i}.jpg',backdrop='#f1dcc0',specs={'本体尺寸':main,'整体尺寸':full,'参考范围':ref},models=[dict(id=i,name=zh,file=f'model/{n}.glb',note='',orbit='-30deg 70deg auto')]),ensure_ascii=False,indent=2)+'\n','utf8')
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
| 骨骼 / 动作 | 无，静态模型 |
| 原点 | 底面中心，放在地面或桌面上即可 |
| 单位和朝向 | 米，Y 轴朝上{'，长轴沿 X' if i in LAY else ''} |
| 已测试的引擎 | 无 |

## 导入

`model/` 里有 GLB 和 FBX，内容相同，选一个用即可。

描边是单独的网格 `{n}_Outline`，需要保持背面剔除；不想要描边，隐藏它就行。

## 来源

原创，由 [`tools/produce/`](../../../tools/produce) 里的脚本生成。

## 许可

[MIT](../../../LICENSE)。
''','utf8'); print(t,i,full,a.tris*2,flush=True)
