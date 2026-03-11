# 全球免费实用 API 列表

本文档记录从 APIs.md 中提取的**不需要验证**、**不与特定国家绑定**且实用的全球性 API，包括网址、请求格式、响应格式等基本信息。

**筛选标准：**
- 无需 API 密钥或验证 (Auth = No)
- 不与特定国家或地区绑定
- 全球性或泛用性服务

**原始文件读取位置:**
- Environment: 第701-750行
- Food & Drink: 第800-815行
- Games & Comics: 第818-900行
- Geocoding: 第921-1000行
- Health: 第1107-1142行
- News: 第1238-1260行
- Open Data: 第1264-1299行
- Science & Math: 第1423-1459行
- Social: 第1531-1550行
- Transportation: 第1688-1737行
- URL Shorteners: 第1764-1786行
- Weather: 第1853-1887行
- 原始文件总行数: 1895行

---

## 🌤️ Weather (天气)

### 1. **7Timer!**
- **网址**: http://www.7timer.info/doc.php?lang=en
- **描述**: 天气预报，特别适用于天文天气
- **Auth**: No
- **HTTPS**: No
- **CORS**: Unknown
- **适用场景**: 天文观测、户外活动规划

### 2. **AviationWeather**
- **网址**: https://www.aviationweather.gov/dataserver
- **描述**: NOAA 航空天气预报和观测数据
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: Unknown
- **适用场景**: 航空相关天气查询

### 3. **MetaWeather**
- **网址**: https://www.metaweather.com/api/
- **描述**: 天气查询
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: No
- **适用场景**: 全球天气查询
- **响应格式**: JSON

### 4. **ODWeather**
- **网址**: http://api.oceandrivers.com/static/docs.html
- **描述**: 天气和天气网络摄像头
- **Auth**: No
- **HTTPS**: No
- **CORS**: Unknown
- **适用场景**: 海洋天气查询

### 5. **Open-Meteo** ⭐ 推荐
- **网址**: https://open-meteo.com/
- **描述**: 全球天气预报 API（非商业用途）
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: Yes
- **适用场景**: 全球天气查询、历史天气数据
- **特点**: 无需API密钥，支持历史数据

### 6. **openSenseMap**
- **网址**: https://api.opensensemap.org/
- **描述**: 个人气象站数据（senseBoxes）
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: Yes
- **适用场景**: 获取分布式传感器数据

### 7. **RainViewer**
- **网址**: https://www.rainviewer.com/api.html
- **描述**: 从互联网收集的雷达数据
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: Unknown
- **适用场景**: 降雨雷达数据

### 8. **weather-api**
- **网址**: https://github.com/robertoduessmann/weather-api
- **描述**: 免费天气查询 RESTful API
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: No
- **适用场景**: 简单天气查询

---

## 🌍 Environment (环境)

### 1. **CO2 Offset**
- **网址**: https://co2offset.io/api.html
- **描述**: 计算和验证碳足迹
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: Unknown
- **适用场景**: 碳排放计算

### 2. **PM2.5 Open Data Portal**
- **网址**: https://pm25.lass-net.org/#apis
- **描述**: 开放低成本 PM2.5 传感器数据
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: Unknown
- **适用场景**: 空气质量监测

### 3. **Website Carbon**
- **网址**: https://api.websitecarbon.com/
- **描述**: 估算网页加载的碳足迹
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: Unknown
- **适用场景**: 网站碳排放评估

---

## 📍 Geocoding (地理编码/地图)

### 1. **administrative-divisons-db**
- **网址**: https://github.com/kamikazechaser/administrative-divisions-db
- **描述**: 获取国家的所有行政区划
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: Yes
- **适用场景**: 获取行政区划数据

### 2. **Airtel IP**
- **网址**: https://sys.airtel.lv/ip2country/1.1.1.1/?full=true
- **描述**: IP 地理定位 API，从多个来源收集数据
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: Unknown
- **适用场景**: IP 地址定位

### 3. **Cartes.io**
- **网址**: https://github.com/M-Media-Group/Cartes.io/wiki/API
- **描述**: 为任何事物创建地图和标记
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: Unknown
- **适用场景**: 自定义地图标记

### 4. **Country** ⭐ 推荐
- **网址**: http://country.is/
- **描述**: 从 IP 获取访问者的国家
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: Yes
- **适用场景**: 简单的 IP 到国家转换

### 5. **Ducks Unlimited**
- **网址**: https://gis.ducks.org/datasets/du-university-chapters/api
- **描述**: API 探索器，提供位置和城市的查询 URL 和 JSON 响应
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: No
- **适用场景**: 地理位置查询

### 6. **Geocode.xyz**
- **网址**: https://geocode.xyz/api
- **描述**: 提供全球正向/反向地理编码、批量地理编码和地理解析
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: Unknown
- **适用场景**: 全球地理编码

### 7. **GeographQL**
- **网址**: https://geographql.netlify.app
- **描述**: 国家、州和城市的 GraphQL API
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: Yes
- **适用场景**: 地理数据 GraphQL 查询

### 8. **GeoJS** ⭐ 推荐
- **网址**: https://www.geojs.io/
- **描述**: 支持 ChatOps 集成的 IP 地理定位
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: Yes
- **适用场景**: IP 地理定位

### 9. **Geokeo** ⭐ 推荐
- **网址**: https://geokeo.com
- **描述**: Geokeo 地理编码服务，每天 2500 个免费 API 请求
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: Yes
- **适用场景**: 地理编码

### 10. **GeoNames**
- **网址**: http://www.geonames.org/export/web-services.html
- **描述**: 地名和其他地理数据
- **Auth**: No
- **HTTPS**: No
- **CORS**: Unknown
- **适用场景**: 地名查询

### 11. **geoPlugin** ⭐ 推荐
- **网址**: https://www.geoplugin.com
- **描述**: IP 地理定位和货币转换
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: Yes
- **适用场景**: IP 定位和货币转换

### 12. **Graph Countries**
- **网址**: https://github.com/lennertVanSever/graphcountries
- **描述**: 国家相关数据，如货币、语言、旗帜、区域+子区域和边境国家
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: Unknown
- **适用场景**: 国家信息查询

### 13. **HelloSalut**
- **网址**: https://fourtonfish.com/project/hellosalut-api/
- **描述**: 根据用户语言获取 hello 翻译
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: Unknown
- **适用场景**: 语言翻译

### 14. **IP 2 Country** ⭐ 推荐
- **网址**: https://ip2country.info
- **描述**: 将 IP 映射到国家
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: Unknown
- **适用场景**: IP 到国家映射

### 15. **IP Address Details** ⭐ 推荐
- **网址**: https://ipinfo.io/
- **描述**: 使用 ip 地址查找地理位置
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: Unknown
- **适用场景**: IP 地理定位

### 16. **IP Vigilante**
- **网址**: https://www.ipvigilante.com/
- **描述**: 免费 IP 地理定位 API
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: Unknown
- **适用场景**: IP 定位

### 17. **ip-api**
- **网址**: https://ip-api.com/docs
- **描述**: 使用 IP 地址或域名查找位置
- **Auth**: No
- **HTTPS**: No
- **CORS**: Unknown
- **适用场景**: IP 位置查询

### 18. **ipapi.co** ⭐ 推荐
- **网址**: https://ipapi.co/api/#introduction
- **描述**: 查找 IP 地址位置信息
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: Yes
- **适用场景**: IP 定位

### 19. **IPGEO**
- **网址**: https://api.techniknews.net/ipgeo/
- **描述**: 无限免费 IP 地址 API，提供有用信息
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: Unknown
- **适用场景**: IP 地理定位

### 20. **Nominatim** ⭐ 推荐
- **网址**: https://nominatim.org/release-docs/latest/api/Overview/
- **描述**: 提供全球正向/反向地理编码
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: Yes
- **适用场景**: 开源地理编码（OpenStreetMap）

### 21. **OnWater**
- **网址**: https://onwater.io/
- **描述**: 确定纬度/经度是在水上还是陆地上
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: Unknown
- **适用场景**: 地理位置判断

### 22. **Open Topo Data** ⭐ 推荐
- **网址**: https://www.opentopodata.org
- **描述**: 纬度和经度的海拔和海洋深度
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: No
- **适用场景**: 高程数据

### 23. **OpenStreetMap** ⭐ 推荐
- **网址**: http://wiki.openstreetmap.org/wiki/API
- **描述**: 导航、地理定位和地理数据
- **Auth**: `OAuth`
- **HTTPS**: No
- **CORS**: Unknown
- **适用场景**: 开源地图数据

### 24. **Pinball Map**
- **网址**: https://pinballmap.com/api/v1/docs
- **描述**: 公众弹珠机的众包地图
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: Yes
- **适用场景**: 弹珠机位置查询

### 25. **REST Countries** ⭐ 推荐
- **网址**: https://restcountries.com
- **描述**: 通过 RESTful API 获取国家信息
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: Yes
- **适用场景**: 国家信息查询
- **响应格式**: JSON

---

## 🍔 Food & Drink (食品饮料)

### 1. **Open Food Facts** ⭐ 推荐
- **网址**: https://world.openfoodfacts.org/data
- **描述**: 食品产品数据库
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: Unknown
- **适用场景**: 食品营养信息查询

### 2. **PunkAPI**
- **网址**: https://punkapi.com/
- **描述**: Brewdog 啤酒配方
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: Unknown
- **适用场景**: 啤酒信息查询

### 3. **Rustybeer**
- **网址**: https://rustybeer.herokuapp.com/
- **描述**: 啤酒酿造工具
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: No
- **适用场景**: 家庭酿酒

---

## 🎮 Games & Entertainment (游戏和娱乐)

### 1. **Board Game Geek** ⭐ 推荐
- **网址**: https://boardgamegeek.com/wiki/page/BGG_XML_API2
- **描述**: 棋盘游戏、RPG 和视频游戏
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: No

### 2. **CheapShark** ⭐ 推荐
- **网址**: https://www.cheapshark.com/api
- **描述**: Steam/PC 游戏价格和优惠
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: Yes

### 3. **Chess.com**
- **网址**: https://www.chess.com/news/view/published-data-api
- **描述**: Chess.com 只读 REST API
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: Unknown

### 4. **Chuck Norris Database**
- **网址**: http://www.icndb.com/api/
- **描述**: 笑话
- **Auth**: No
- **HTTPS**: No
- **CORS**: Unknown

### 5. **Comic Vine**
- **网址**: https://comicvine.gamespot.com/api/documentation
- **描述**: 漫画
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: Unknown

### 6. **Deck of Cards**
- **网址**: http://deckofcardsapi.com/
- **描述**: 一副扑克牌
- **Auth**: No
- **HTTPS**: No
- **CORS**: Unknown

### 7. **Disney** ⭐ 推荐
- **网址**: https://disneyapi.dev
- **描述**: 迪士尼角色信息
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: Yes

### 8. **Dungeons and Dragons**
- **网址**: https://www.dnd5eapi.co/docs/
- **描述**: 龙与地下城第5版法术、职业、怪物等参考
- **Auth**: No
- **HTTPS**: No
- **CORS**: No

### 9. **Dungeons and Dragons (Alternate)** ⭐ 推荐
- **网址**: https://open5e.com/
- **描述**: 包括 SRD 的所有怪物和法术以及搜索 API
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: Yes

### 10. **FreeToGame** ⭐ 推荐
- **网址**: https://www.freetogame.com/api-doc
- **描述**: 免费游戏数据库
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: Yes

### 11. **Fun Facts**
- **网址**: https://asli-fun-fact-api.herokuapp.com/
- **描述**: 随机趣事
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: Yes

### 12. **FunTranslations**
- **网址**: https://api.funtranslations.com/
- **描述**: 将文本翻译成有趣的语言
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: Yes

### 13. **GamerPower**
- **网址**: https://www.gamerpower.com/api-read
- **描述**: 游戏赠品追踪器
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: Yes

### 14. **Geek-Jokes**
- **网址**: https://github.com/sameerkumar18/geek-joke-api
- **描述**: 获取随机极客/编程相关笑话
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: Yes

### 15. **JokeAPI** ⭐ 推荐
- **网址**: https://sv443.net/jokeapi/v2/
- **描述**: 编程、杂项和黑暗笑话
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: Yes

### 16. **Jservice**
- **网址**: http://jservice.io
- **描述**: 危险问题数据库
- **Auth**: No
- **HTTPS**: No
- **CORS**: Unknown

### 17. **MMO Games**
- **网址**: https://www.mmobomb.com/api
- **描述**: MMO 游戏数据库、新闻和赠品
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: No

### 18. **Open Trivia** ⭐ 推荐
- **网址**: https://opentdb.com/api_config.php
- **描述**: 问答问题
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: Unknown

### 19. **RPS 101**
- **网址**: https://rps101.pythonanywhere.com/api
- **描述**: 101 个物体的石头剪刀布
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: Yes

---

## 📰 News (新闻)

### 1. **Spaceflight News** ⭐ 推荐
- **网址**: https://spaceflightnewsapi.net
- **描述**: 航天相关新闻 🚀
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: Yes

---

## 📊 Open Data (开放数据)

### 1. **BotsArchive**
- **网址**: https://botsarchive.com/docs.html
- **描述**: 数据库中可用 Telegram 机器人的 JSON 格式详细信息
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: Unknown

### 2. **Microlink.io** ⭐ 推荐
- **网址**: https://microlink.io
- **描述**: 从任何网站提取结构化数据
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: Yes

### 3. **Nobel Prize** ⭐ 推荐
- **网址**: https://www.nobelprize.org/about/developer-zone-2/
- **描述**: 关于诺贝尔奖和事件的开放数据
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: Yes

### 4. **openAFRICA**
- **网址**: https://africaopendata.org/
- **描述**: 非洲开放数据的大型数据集存储库
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: Unknown

### 5. **OpenSanctions**
- **网址**: https://www.opensanctions.org/docs/api/
- **描述**: 关于国际制裁、犯罪和政治敏感人物的数据
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: Yes

### 6. **Teleport**
- **网址**: https://developers.teleport.org/
- **描述**: 生活质量数据
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: Unknown

### 7. **Universities List**
- **网址**: https://github.com/Hipo/university-domains-list
- **描述**: 大学名称、国家和域名
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: Unknown

---

## 🔬 Science & Math (科学数学)

### 1. **arcsecond.io**
- **网址**: https://api.arcsecond.io/
- **描述**: 多个天文数据源
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: Unknown

### 2. **arXiv** ⭐ 推荐
- **网址**: https://arxiv.org/help/api/user-manual
- **描述**: 策展研究共享平台：物理、数学、定量金融和经济学
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: Unknown

### 3. **GBIF**
- **网址**: https://www.gbif.org/developer/summary
- **描述**: 全球生物多样性信息机构
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: Yes

### 4. **iDigBio**
- **网址**: https://github.com/idigbio/idigbio-search-api/wiki
- **描述**: 访问来自世界各地组织的数百万博物馆标本
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: Unknown

### 5. **inspirehep.net**
- **网址**: https://github.com/inspirehep/rest-api-doc
- **描述**: 高能物理信息系统
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: Unknown

### 6. **isEven (humor)**
- **网址**: https://isevenapi.xyz/
- **描述**: 检查数字是否为偶数
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: Unknown

### 7. **ITIS**
- **网址**: https://www.itis.gov/ws_description.html
- **描述**: 综合分类信息系统
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: Unknown

### 8. **Launch Library 2** ⭐ 推荐
- **网址**: https://thespacedevs.com/llapi
- **描述**: 航天发射和事件数据库
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: Yes

### 9. **Minor Planet Center**
- **网址**: http://www.asterank.com/mpc
- **描述**: Asterank.com 信息
- **Auth**: No
- **HTTPS**: No
- **CORS**: Unknown

### 10. **NASA** ⭐ 推荐
- **网址**: https://api.nasa.gov
- **描述**: NASA 数据，包括图像
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: No

### 11. **Newton**
- **网址**: https://newton.vercel.app
- **描述**: 符号和算术数学计算器
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: No

### 12. **Noctua**
- **网址**: https://api.noctuasky.com/api/v1/swaggerdoc/
- **描述**: 用于访问 NoctuaSky 功能的 REST API
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: Unknown

### 13. **Numbers**
- **网址**: http://numbersapi.com
- **描述**: 关于数字的事实
- **Auth**: No
- **HTTPS**: No
- **CORS**: No

### 14. **Ocean Facts**
- **网址**: https://oceanfacts.herokuapp.com/
- **描述**: 与海洋学物理科学相关的事实
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: Unknown

### 15. **Open Notify**
- **网址**: http://open-notify.org/Open-Notify-API/
- **描述**: 国际空间站宇航员、当前位置等
- **Auth**: No
- **HTTPS**: No
- **CORS**: No

### 16. **Open Science Framework**
- **网址**: https://developer.osf.io
- **描述**: 研究设计、研究材料、数据、手稿等的存储库和档案
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: Unknown

### 17. **Purple Air**
- **网址**: https://www2.purpleair.com/
- **描述**: 实时空气质量监测
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: Unknown

### 18. **Remote Calc**
- **网址**: https://github.com/elizabethadegbaju/remotecalc
- **描述**: 解码 base64 编码并解析它，以 JSON 格式返回计算解决方案
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: Yes

### 19. **SHARE**
- **网址**: https://share.osf.io/api/v2/
- **描述**: 关于研究和学术活动的免费、开放数据集
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: No

### 20. **SpaceX** ⭐ 推荐
- **网址**: https://github.com/r-spacex/SpaceX-API
- **描述**: 公司、车辆、发射台和发射数据
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: No

### 21. **SpaceX (GraphQL)**
- **网址**: https://api.spacex.land/graphql/
- **描述**: GraphQL，公司、船只、发射台和发射数据
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: Unknown

### 22. **Sunrise and Sunset** ⭐ 推荐
- **网址**: https://sunrise-sunset.org/api
- **描述**: 给定纬度和经度的日出和日落时间
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: No

### 23. **Times Adder**
- **网址**: https://github.com/FranP-code/API-Times-Adder
- **描述**: 使用此 API 可以添加发送数组中的每个时间
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: No

### 24. **TLE**
- **网址**: https://tle.ivanstanojevic.me/#/docs
- **描述**: 卫星信息
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: No

### 25. **USGS Earthquake Hazards Program** ⭐ 推荐
- **网址**: https://earthquake.usgs.gov/fdsnws/event/1/
- **描述**: 地震数据实时
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: No

### 26. **USGS Water Services**
- **网址**: https://waterservices.usgs.gov/
- **描述**: 河流和湖泊的水质和水位信息
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: No

### 27. **World Bank** ⭐ 推荐
- **网址**: https://datahelpdesk.worldbank.org/knowledgebase/topics/125589
- **描述**: 世界数据
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: No

### 28. **xMath**
- **网址**: https://x-math.herokuapp.com/
- **描述**: 随机数学表达式
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: Yes

---

## 🏥 Health (健康)

### 1. **Coronavirus** ⭐ 推荐
- **网址**: https://pipedream.com/@pravin/http-api-for-latest-wuhan-coronavirus-data-2019-ncov-p_G6CLVM/readme
- **描述**: 最新 COVID-19 数据的 HTTP API
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: Unknown

### 2. **Covid-19** ⭐ 推荐
- **网址**: https://covid19api.com/
- **描述**: Covid 19 传播、感染和恢复
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: Yes

### 3. **Covid-19 (Alternate)**
- **网址**: https://github.com/M-Media-Group/Covid-19-API
- **描述**: 每个国家的 Covid 19 病例、死亡和恢复
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: Yes

### 4. **Covid-19 Government Response**
- **网址**: https://covidtracker.bsg.ox.ac.uk
- **描述**: 对抗 Covid-19 大流行的政府措施追踪器
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: Yes

### 5. **Covid-19 JHU CSSE**
- **网址**: https://nuttaphat.com/covid19-api/
- **描述**: 基于 JHU CSSE 的 Covid19 病例开源 API
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: Yes

### 6. **Covid-19 Live Data**
- **网址**: https://github.com/mathdroid/covid-19-api
- **描述**: Covid 19 的全球和国家每日摘要、确诊病例、恢复和死亡数据
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: Yes

### 7. **Dataflow Kit COVID-19**
- **网址**: https://covid-19.dataflowkit.com
- **描述**: 每小时将 COVID-19 实时统计数据整合到站点中
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: Unknown

### 8. **Humanitarian Data Exchange**
- **网址**: https://data.humdata.org/
- **描述**: 人道主义数据交换 (HDX) 是跨危机和组织共享数据的开放平台
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: Unknown

### 9. **LAPIS**
- **网址**: https://cov-spectrum.ethz.ch/public
- **描述**: 来自公共来源的 SARS-CoV-2 基因组序列
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: Yes

### 10. **Open Disease** ⭐ 推荐
- **网址**: https://disease.sh/
- **描述**: 当前 COVID-19 和流感病例及更多内容的 API
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: Yes

### 11. **Quarantine**
- **网址**: https://quarantine.country/coronavirus/api/
- **描述**: 带有免费 COVID-19 实时更新的冠状病毒 API
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: Yes

---

## 🚗 Transportation (交通)

### 1. **ADS-B Exchange** ⭐ 推荐
- **网址**: https://www.adsbexchange.com/data/
- **描述**: 访问任何和所有空中飞行器的实时和历史数据
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: Unknown

### 2. **airportsapi**
- **网址**: https://airport-web.appspot.com/api/docs/
- **描述**: 按 ICAO 代码获取机场名称和网站 URL
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: Unknown

### 3. **AviationAPI**
- **网址**: https://docs.aviationapi.com
- **描述**: FAA 航图和出版物、机场信息以及机场天气
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: No

### 4. **Community Transit**
- **网址**: https://github.com/transitland/transitland-datastore/blob/master/README.md#api-endpoints
- **描述**: Transitland API
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: Unknown

### 5. **OpenSky Network** ⭐ 推荐
- **网址**: https://opensky-network.org/apidoc/index.html
- **描述**: 免费实时 ADS-B 航空数据
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: Unknown

### 6. **REFUGE Restrooms**
- **网址**: https://www.refugerestrooms.org/api/docs/#!/restrooms
- **描述**: 为跨性别者、双性人和性别不符合规范的个人提供安全的厕所使用权
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: Unknown

### 7. **TransitLand** ⭐ 推荐
- **网址**: https://www.transit.land/documentation/datastore/api-endpoints.html
- **描述**: 交通聚合
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: Unknown

---

## 🔗 URL Shorteners (URL缩短)

### 1. **1pt** ⭐ 推荐
- **网址**: https://github.com/1pt-co/api/blob/main/README.md
- **描述**: 一个简单的 URL 缩短器
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: Yes

### 2. **CleanURI** ⭐ 推荐
- **网址**: https://cleanuri.com/docs
- **描述**: URL 缩短服务
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: Yes

### 3. **Drivet URL Shortener**
- **网址**: https://wiki.drivet.xyz/en/url-shortener/add-links
- **描述**: 轻松快速地缩短长 URL
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: Unknown

### 4. **Free Url Shortener**
- **网址**: https://ulvis.net/developer.html
- **描述**: 免费 URL 缩短器提供强大的 API 与其他站点交互
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: Unknown

### 5. **Git.io**
- **网址**: https://github.blog/2011-11-10-git-io-github-url-shortener/
- **描述**: Git.io URL 缩短器
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: Unknown

### 6. **GoTiny** ⭐ 推荐
- **网址**: https://github.com/robvanbakel/gotiny-api
- **描述**: 轻量级 URL 缩短器，专注于开发者和最终用户的易用性
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: Yes

### 7. **Mgnet.me**
- **网址**: http://mgnet.me/api.html
- **描述**: 种子 URL 缩短 API
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: No

### 8. **owo**
- **网址**: https://owo.vc/api
- **描述**: 一个简单的链接混淆器/缩短器
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: Unknown

### 9. **Short Link**
- **网址**: https://github.com/FayasNoushad/Short-Link-API
- **描述**: 短 URL 支持这么多域
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: Unknown

### 10. **Shrtcode** ⭐ 推荐
- **网址**: https://shrtco.de/docs
- **描述**: URL 缩短器，支持多个域
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: Yes

---

## 📱 Social (社交)

### 1. **4chan**
- **网址**: https://github.com/4chan/4chan-API
- **描述**: 专注于各种主题的基于简单图像的公告板
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: Yes

### 2. **aztro**
- **网址**: https://aztro.sameerkumar.website/
- **描述**: 昨天、今天和明天的每日星座运势信息
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: Unknown

### 3. **Doge-Meme**
- **网址**: https://api.doge-meme.lol/docs
- **描述**: 来自 r/dogecoin 的带有 'Meme' 标签的热门帖子
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: Yes

### 4. **Fuck Off as a Service**
- **网址**: https://www.foaas.com
- **描述**: 叫某人滚蛋
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: Unknown

### 5. **HackerNews** ⭐ 推荐
- **网址**: https://github.com/HackerNews/API
- **描述**: 计算机科学和创业的社会新闻
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: Unknown

### 6. **Hashnode**
- **网址**: https://hashnode.com
- **描述**: 为开发者构建的博客平台
- **Auth**: No
- **HTTPS**: Yes
- **CORS**: Unknown

### 7. **Music APIs**
- **描述**: 以下是无需认证的音乐类 API
  - **Bandsintown**: https://app.swaggerhub.com/apis/Bandsintown/PublicAPI/3.0.0
  - **Gaana**: https://github.com/cyberboysumanjay/GaanaAPI
  - **Genrenator**: https://binaryjazz.us/genrenator-api/
  - **iTunes Search**: https://affiliate.itunes.apple.com/resources/documentation/itunes-store-web-service-search-api/
  - **JioSaavn**: https://github.com/cyberboysumanjay/JioSaavnAPI
  - **Lyrics.ovh**: https://lyricsovh.docs.apiary.io
  - **MusicBrainz**: https://musicbrainz.org/doc/Development/XML_Web_Service/Version_2
  - **Openwhyd**: https://openwhyd.github.io/openwhyd/API
  - **Radio Browser**: https://api.radio-browser.info/
  - **Songsterr**: https://www.songsterr.com/a/wa/api/

---

## 📊 统计总结

| 类别 | 全球性 API 总数 | 推荐 API (⭐) |
|------|---------------------|---------------|
| Weather | 8 | 1 |
| Environment | 3 | 0 |
| Geocoding | 25 | 10 |
| Food & Drink | 3 | 1 |
| Games & Entertainment | 21 | 6 |
| News | 1 | 1 |
| Open Data | 7 | 2 |
| Science & Math | 28 | 8 |
| Health | 11 | 4 |
| Transportation | 7 | 3 |
| URL Shorteners | 10 | 4 |
| Social | 7+10 | 1 |
| **总计** | **141** | **41** |

---

## 🌟 特别推荐（全球性）

### 天气类
1. **Open-Meteo** - 全球天气，无密钥，支持历史数据

### 地理编码类
1. **Country** - 最简单的 IP 到国家转换
2. **REST Countries** - 完整的国家信息 API
3. **Nominatim** - 开源地理编码（OpenStreetMap）
4. **geoPlugin** - IP 定位 + 货币转换
5. **GeoJS** - IP 地理定位，支持 ChatOps
6. **Geokeo** - 每天 2500 次免费请求
7. **IP Address Details (ipinfo.io)** - 详细 IP 信息
8. **ipapi.co** - 完整的 IP 位置信息
9. **Open Topo Data** - 高程数据

### 游戏娱乐类
1. **Rick and Morty** - 瑞克和莫蒂信息
2. **Open Trivia** - 问答问题
3. **Disney** - 迪士尼角色信息
4. **Dungeons and Dragons (Alternate)** - D&D 5E 数据
5. **FreeToGame** - 免费游戏数据库
6. **JokeAPI** - 笑话 API
7. **CheapShark** - 游戏价格追踪
8. **Board Game Geek** - 棋盘游戏数据

### 科学类
1. **NASA** - NASA 数据和图像
2. **SpaceX** - 航天发射数据
3. **Sunrise and Sunset** - 日出日落时间
4. **USGS Earthquake** - 实时地震数据
5. **World Bank** - 世界银行数据
6. **Launch Library 2** - 航天发射数据库
7. **arXiv** - 学术论文预印本

### 健康类
1. **Open Disease** - COVID-19 和流感数据
2. **Covid-19** - 多个 COVID 数据源

### 交通类
1. **ADS-B Exchange** - 实时航班数据
2. **OpenSky Network** - 免费航空数据
3. **TransitLand** - 交通聚合

### 开放数据类
1. **Microlink.io** - 网页数据提取
2. **Nobel Prize** - 诺贝尔奖数据

### URL缩短类
1. **1pt** - 简单 URL 缩短器
2. **CleanURI** - URL 缩短服务
3. **GoTiny** - 轻量级 URL 缩短器
4. **Shrtcode** - 多域 URL 缩短器

### 社交类
1. **HackerNews** - 技术新闻

---

## 💡 使用建议

1. **天气 API**: 优先使用 Open-Meteo，无需注册，支持历史数据
2. **IP 定位**: Country 最简单，ipapi.co 功能最全
3. **国家信息**: REST Countries 数据最全面
4. **地理编码**: Nominatim 是开源首选
5. **游戏数据**: Pokéapi、Rick and Morty API 数据丰富
6. **科学数据**: NASA API 提供丰富的图像和数据
7. **测试**: 建议先用免费 API 测试，再考虑付费方案

---

**文档生成时间**: 2026-02-28
**数据来源**: APIs.md
**筛选标准**: 无需验证 + 全球性/泛用性
