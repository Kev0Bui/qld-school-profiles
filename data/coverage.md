# Parser coverage

Generated 2026-12-27 13:53 UTC from 3756 parsed state school annual reports.

## Parse status by year

| Year | ok | partial | failed | total |
|---:|---:|---:|---:|---:|
| 2023 | 1116 | 115 | 8 | 1239 |
| 2024 | 1131 | 112 | 11 | 1254 |
| 2025 | 1143 | 107 | 13 | 1263 |
| **All** | **3390** | **334** | **32** | **3756** |

## Field fill rate

Percentage of reports where the field has at least one non-null, non-empty value. Fields marked with †  can be legitimately empty for some school types (special schools, tiny schools); the fill rate reflects actual presence, not an error.

| Field | Fill rate |
|---|---:|
| `contact.postal_address` | 100% (3752/3756) |
| `contact.phone` | 100% (3748/3756) |
| `contact.email` | 100% (3752/3756) |
| `contact.website` | 100% (3752/3756) |
| `school_context.coeducational_or_single_sex` | 100% (3752/3756) |
| `school_context.independent_public_school` | 100% (3752/3756) |
| `school_context.year_levels_offered` | 100% (3752/3756) |
| `enrolments (any row)` | 99% (3721/3756) |
| `class_sizes (any row) †` | 94% (3543/3756) |
| `parent_survey (any item) †` | 97% (3635/3756) |
| `student_survey (any item) †` | 91% (3426/3756) |
| `staff_survey (any item) †` | 99% (3703/3756) |
| `sda (any row)` | 99% (3714/3756) |
| `workforce (any row)` | 99% (3722/3756) |
| `overall_attendance` | 98% (3687/3756) |
| `attendance_by_year_level (any row)` | 98% (3693/3756) |

## Per-school summary

| Centre | School | 2023 | 2024 | 2025 |
|---|---|---|---|---|
| `10` | Bowen State School | ok | ok | ok |
| `1001` | Dirranbandi P-10 State School | ok | partial | partial |
| `1002` | Yungaburra State School | ok | ok | ok |
| `1004` | Aspley East State School | ok | ok | ok |
| `1006` | Gleneagle State School | ok | ok | ok |
| `1007` | Severnlea State School | partial | ok | ok |
| `1008` | Tully State School | ok | ok | ok |
| `1009` | Lake Clarendon State School | ok | ok | ok |
| `1010` | Lower Tully State School | partial | partial | partial |
| `1016` | Stafford Heights State School | ok | ok | ok |
| `1018` | The Caves State School | ok | ok | ok |
| `1019` | Bedourie State School | ok | ok | ok |
| `102` | Springsure State School | ok | ok | ok |
| `1022` | Daintree State School | ok | ok | ok |
| `1025` | Corinda State School | ok | ok | ok |
| `1026` | Seven Hills State School | ok | ok | ok |
| `1027` | Farnborough State School | ok | ok | ok |
| `103` | St Lawrence State School | ok | ok | ok |
| `1030` | Murray River Upper State School | ok | ok | ok |
| `1035` | Brooweena State School | ok | ok | ok |
| `1037` | Mount Tyson State School | ok | ok | ok |
| `1041` | Bardon State School | ok | ok | ok |
| `1044` | Carole Park State School | ok | ok | ok |
| `1047` | Bymount East State School | ok | ok | ok |
| `105` | Taroom State School | ok | ok | ok |
| `1051` | Grantham State School | ok | ok | ok |
| `1056` | Grosmont State School | failed | failed | failed |
| `106` | Tent Hill Lower State School | ok | ok | ok |
| `1060` | Hayman Island State School | ok | ok | ok |
| `1061` | Lockrose State School | partial | partial | partial |
| `1065` | Wondai State School | partial | ok | partial |
| `1066` | Branyan Road State School | ok | ok | ok |
| `1067` | Mount Isa Central State School | ok | ok | ok |
| `1069` | Toogoolawah State School | ok | ok | ok |
| `107` | Tiaro State School | partial | partial | ok |
| `1071` | Broadwater State School | ok | ok | ok |
| `1078` | Kogan State School | ok | partial | partial |
| `108` | Ironside State School | — | ok | ok |
| `1084` | Cooyar State School | partial | ok | ok |
| `1089` | Glenore Grove State School | ok | ok | ok |
| `1090` | Mayfield State School | ok | ok | ok |
| `1096` | Taabinga State School | ok | ok | ok |
| `1098` | Yarwun State School | partial | partial | ok |
| `11` | Windsor State School | ok | ok | ok |
| `110` | Toowoomba North State School | ok | ok | ok |
| `1109` | Mount Molloy State School | ok | ok | ok |
| `111` | Goombungee State School | ok | ok | ok |
| `1111` | Mount Tarampa State School | partial | ok | ok |
| `1112` | Taigum State School | ok | ok | ok |
| `1116` | Inala State School | ok | ok | ok |
| `1118` | Trebonne State School | ok | ok | ok |
| `1119` | Lochington State School | ok | ok | ok |
| `1120` | Milman State School | ok | ok | ok |
| `1122` | Marmor State School | ok | ok | ok |
| `1124` | Builyan State School | ok | ok | ok |
| `1129` | Burra Burri State School | failed | failed | failed |
| `113` | Townsville Central State School | ok | ok | ok |
| `1130` | Hamilton State School | ok | ok | ok |
| `1131` | Seville Road State School | ok | ok | ok |
| `1133` | Brigalow State School | partial | partial | ok |
| `1136` | Grovely State School | ok | ok | ok |
| `114` | Haigslea State School | ok | ok | ok |
| `1140` | Lowmead State School | ok | ok | ok |
| `1141` | Pinnacle State School | ok | ok | ok |
| `1143` | Kenmore South State School | ok | ok | ok |
| `1145` | Karara State School | ok | ok | ok |
| `1147` | Wheatvale State School | ok | ok | partial |
| `1148` | Leichhardt State School | ok | ok | ok |
| `1149` | Wavell Heights State School | ok | ok | ok |
| `115` | Amberley District State School | ok | ok | ok |
| `1152` | Warwick West State School | — | — | ok |
| `1155` | Proston State School | ok | ok | ok |
| `1159` | Wartburg State School | ok | ok | ok |
| `116` | Warwick Central State School | ok | ok | ok |
| `1164` | Ballandean State School | ok | partial | partial |
| `1165` | Cooroy State School | ok | ok | ok |
| `1166` | Mount Kilcoy State School | ok | ok | ok |
| `1168` | Currumbin State School | ok | ok | ok |
| `117` | Cordalba State School | ok | ok | ok |
| `1170` | Dulacca State School | ok | ok | ok |
| `1172` | Farleigh State School | ok | partial | partial |
| `1173` | Bloomfield River State School | ok | ok | ok |
| `1174` | Rangeville State School | ok | ok | ok |
| `1175` | Finch Hatton State School | partial | ok | ok |
| `1177` | Murray's Bridge State School | ok | ok | ok |
| `1179` | Eromanga State School | ok | ok | ok |
| `1185` | Everton Park State School | ok | ok | ok |
| `1187` | Kaimkillenbun State School | ok | ok | ok |
| `1189` | Mount Marrow State School | ok | ok | ok |
| `119` | Westwood State School | ok | ok | ok |
| `1191` | Boyne Island State School | ok | ok | ok |
| `1192` | Wallaville State School | partial | partial | ok |
| `1194` | Queens Beach State School | ok | ok | ok |
| `1195` | The Hall State School | ok | ok | ok |
| `1200` | Narangba State School | ok | ok | ok |
| `1203` | Townview State School | ok | ok | ok |
| `1205` | Federal State School | ok | ok | ok |
| `1214` | Maidavale State School | ok | ok | ok |
| `1219` | Magnetic Island State School | ok | ok | ok |
| `122` | Woodhill State School | ok | ok | ok |
| `1221` | Gympie South State School | ok | ok | ok |
| `1222` | Manly State School | ok | ok | ok |
| `1225` | Coalstoun Lakes State School | ok | ok | ok |
| `1226` | Dimbulah State School | ok | ok | ok |
| `1227` | Newtown State School | ok | ok | ok |
| `123` | Logan Village State School | ok | ok | ok |
| `1230` | Warrill View State School | ok | ok | ok |
| `1238` | Oakenden State School | ok | ok | ok |
| `124` | Coomera State School | — | — | ok |
| `1240` | Thornlands State School | ok | ok | ok |
| `1241` | Southbrook Central State School | ok | ok | ok |
| `1242` | Glass House Mountains State School | ok | ok | ok |
| `1243` | Northern Peninsula Area State College | ok | ok | ok |
| `1244` | Westmar State School | partial | partial | ok |
| `1245` | Strathpine State School | ok | ok | ok |
| `1247` | Coopers Plains State School | ok | ok | ok |
| `125` | Morayfield State School | ok | ok | ok |
| `1251` | Maroondan State School | ok | ok | ok |
| `1252` | Tamrookum State School | ok | ok | ok |
| `1254` | Cloyna State School | ok | ok | ok |
| `1257` | Geebung State School | ok | ok | ok |
| `1258` | Giru State School | partial | ok | ok |
| `126` | Glenvale State School | ok | ok | ok |
| `1266` | Aratula State School | ok | ok | ok |
| `127` | Tingalpa State School | ok | ok | ok |
| `1271` | Orion State School | ok | ok | partial |
| `1274` | Kingsthorpe State School | ok | ok | ok |
| `1275` | Abergowrie State School | ok | ok | ok |
| `1278` | Thallon State School | partial | ok | ok |
| `1279` | Kairi State School | ok | ok | ok |
| `128` | Upper Mount Gravatt State School | — | — | ok |
| `1289` | Julia Creek State School | partial | partial | partial |
| `129` | Stanwell State School | ok | partial | partial |
| `1291` | Miallo State School | ok | ok | ok |
| `1292` | Harristown State School | ok | ok | ok |
| `1294` | Applethorpe State School | ok | ok | ok |
| `1295` | Surfers Paradise State School | ok | ok | ok |
| `1296` | Wandoan State School P-10 | partial | ok | partial |
| `1299` | Bohlevale State School | ok | ok | ok |
| `13` | Toowong State School | ok | ok | ok |
| `130` | Waterford State School | ok | ok | ok |
| `1302` | The Gap State School | ok | ok | ok |
| `1303` | Yarrabah State School | ok | ok | ok |
| `1309` | Kenilworth State Community College | — | ok | ok |
| `131` | Rosewood State School | ok | ok | ok |
| `1310` | Goomeri State School | ok | ok | ok |
| `1315` | Ravenshoe State School | ok | ok | ok |
| `1317` | Mutarnee State School | partial | partial | ok |
| `1318` | Byfield State School | ok | ok | partial |
| `132` | Stanthorpe State School | ok | ok | ok |
| `1324` | Mission Beach State School | ok | ok | ok |
| `1325` | Rollingstone State School | ok | ok | partial |
| `1329` | Haden State School | partial | ok | ok |
| `1332` | Rathdowney State School | ok | ok | partial |
| `1336` | Redlynch State College | ok | ok | ok |
| `134` | St George State School | ok | ok | ok |
| `1346` | Yelarbon State School | ok | ok | ok |
| `1347` | Elliott Heads State School | ok | ok | ok |
| `1348` | Kingston State School | ok | ok | ok |
| `135` | Cawarral State School | ok | ok | ok |
| `1352` | Conondale State School | ok | partial | partial |
| `1353` | Eungella State School | partial | partial | partial |
| `1357` | Tara Shire State College | ok | ok | ok |
| `1359` | Coominya State School | ok | partial | partial |
| `136` | Cardwell State School | ok | ok | partial |
| `1360` | The Gums State School | partial | ok | ok |
| `1378` | Woolooga State School | ok | ok | ok |
| `1380` | Home Hill State School | ok | ok | ok |
| `1381` | Broadbeach State School | ok | ok | ok |
| `1382` | Mirriwinni State School | partial | partial | partial |
| `1389` | Maryvale State School | ok | ok | ok |
| `1390` | Maleny State School | ok | ok | ok |
| `1391` | Gumlu State School | partial | partial | ok |
| `1394` | McIlwraith State School | ok | ok | ok |
| `1396` | Malanda State School | ok | ok | ok |
| `1397` | Binjour Plateau State School | ok | ok | ok |
| `140` | Pullenvale State School | ok | ok | ok |
| `1400` | McDonnell Creek State School | ok | ok | ok |
| `1405` | Wheatlands State School | ok | ok | ok |
| `1408` | Pindi Pindi State School | ok | ok | ok |
| `141` | Ravenswood State School | ok | ok | ok |
| `1415` | Ambrose State School | ok | ok | ok |
| `1418` | Mulgildie State School | ok | ok | ok |
| `142` | Surat State School | ok | ok | ok |
| `1420` | Mundubbera State College | ok | ok | ok |
| `1423` | Kumbia State School | ok | ok | ok |
| `1425` | St Bernard State School | ok | ok | ok |
| `1427` | Butchers Creek State School | ok | ok | ok |
| `143` | Mansfield State School | ok | ok | ok |
| `1434` | Garbutt State School | ok | ok | ok |
| `1446` | Tanduringie State School | partial | partial | partial |
| `145` | Grandchester State School | ok | partial | partial |
| `1460` | Gargett State School | ok | ok | ok |
| `1462` | Kuraby State School | ok | ok | ok |
| `1463` | Wooloowin State School | ok | ok | ok |
| `1465` | Boynewood State School | ok | ok | ok |
| `1466` | Babinda State School | ok | ok | ok |
| `1467` | Parke State School | ok | ok | ok |
| `1469` | Murarrie State School | ok | ok | ok |
| `1472` | Kulpi State School | partial | partial | partial |
| `1473` | Meandarra State School | ok | ok | ok |
| `1476` | Cannon Hill State School | ok | ok | ok |
| `1478` | Kandanga State School | ok | ok | ok |
| `1479` | Seaforth State School | ok | ok | ok |
| `1481` | Nagoorin State School | ok | partial | partial |
| `1485` | Wilston State School | ok | ok | ok |
| `1486` | Patrick Estate State School | ok | ok | ok |
| `1488` | Russell Island State School | ok | ok | ok |
| `1489` | Ridgelands State School | ok | ok | ok |
| `149` | Glamorgan Vale State School | ok | ok | ok |
| `1491` | Rainworth State School | ok | ok | ok |
| `1494` | Kalamia State School | ok | ok | ok |
| `150` | Tambo State School | ok | ok | ok |
| `1501` | Upper Brookfield State School | ok | ok | ok |
| `1508` | Bungunya State School | partial | partial | failed |
| `151` | Yangan State School | ok | ok | partial |
| `1511` | Mount Murchison State School | ok | ok | ok |
| `1512` | Victoria Point State School | ok | ok | ok |
| `1513` | Monogorilby State School | failed | failed | failed |
| `1515` | Graceville State School | ok | ok | ok |
| `1518` | South Johnstone State School | partial | partial | partial |
| `152` | Mutdapilly State School | partial | partial | ok |
| `1520` | Darra State School | ok | ok | ok |
| `1522` | Cairns West State School | ok | ok | ok |
| `1528` | Silkwood State School | ok | ok | partial |
| `153` | Sandgate State School | ok | ok | ok |
| `1530` | Railway Estate State School | ok | ok | ok |
| `1531` | Mount Surprise State School | ok | ok | ok |
| `1534` | Kin Kin State School | ok | ok | ok |
| `1536` | Urangan Point State School | ok | ok | ok |
| `1538` | Mitchelton State School | ok | ok | ok |
| `154` | Emu Creek State School | ok | ok | ok |
| `1542` | Booyal Central State School | ok | ok | ok |
| `1545` | Birkdale State School | ok | ok | ok |
| `1546` | Berserker Street State School | ok | ok | ok |
| `1549` | Guluguba State School | ok | ok | ok |
| `155` | Allenstown State School | ok | ok | ok |
| `1550` | Calen District State College | ok | ok | ok |
| `1552` | Carina State School | ok | ok | ok |
| `1558` | Jimbour State School | ok | ok | ok |
| `1560` | Scarborough State School | ok | ok | ok |
| `1565` | Blair State School | ok | ok | ok |
| `1568` | Burleigh Heads State School | ok | ok | ok |
| `157` | Millchester State School | ok | ok | ok |
| `1571` | Coolum State School | ok | ok | ok |
| `1572` | Andergrove State School | ok | ok | ok |
| `1573` | Thabeban State School | ok | ok | ok |
| `158` | Beaudesert State School | ok | ok | ok |
| `1584` | Marlborough State School | ok | ok | ok |
| `1586` | Merrimac State School | ok | ok | ok |
| `159` | Mudgeeraba Creek State School | ok | ok | ok |
| `1592` | Glenala State High School | ok | ok | ok |
| `1593` | Holland Park State School | ok | ok | ok |
| `1594` | Quilpie State College | partial | ok | ok |
| `1595` | Swayneville State School | ok | ok | ok |
| `1598` | Beerburrum State School | ok | ok | ok |
| `16` | Brookfield State School | ok | ok | ok |
| `160` | Cedar Creek State School | ok | ok | ok |
| `1603` | Boondall State School | ok | ok | ok |
| `1605` | Baralaba State School | ok | ok | ok |
| `1608` | Gumdale State School | ok | ok | ok |
| `161` | Bundaberg North State School | ok | ok | ok |
| `1614` | Wonga Beach State School | partial | ok | ok |
| `1615` | Talwood State School | ok | ok | ok |
| `1617` | Glenwood State School | ok | ok | ok |
| `162` | Clontarf Beach State School | ok | ok | ok |
| `1623` | Shorncliffe State School | ok | ok | ok |
| `1629` | Amiens State School | ok | ok | ok |
| `163` | Killarney P-10 State School | ok | ok | ok |
| `1630` | Coolangatta State School | ok | ok | ok |
| `1631` | Benarkin State School | ok | ok | ok |
| `1634` | Yandaran State School | ok | ok | ok |
| `1637` | Moorooka State School | ok | ok | ok |
| `1638` | Rochedale State School | ok | ok | ok |
| `164` | Humpybong State School | ok | ok | ok |
| `165` | Croydon State School | ok | ok | ok |
| `1655` | Prospect Creek State School | partial | partial | ok |
| `1659` | Jambin State School | partial | partial | ok |
| `166` | Oakey State School | ok | ok | ok |
| `1660` | Innisfail East State School | ok | ok | ok |
| `1663` | Biddeston State School | ok | ok | partial |
| `1667` | Durong South State School | partial | ok | ok |
| `1668` | Centenary State High School | ok | ok | ok |
| `1669` | Brighton State School | ok | ok | ok |
| `167` | Mossman State School | ok | ok | ok |
| `1670` | Dajarra State School | ok | partial | partial |
| `1672` | Beaconsfield State School | ok | ok | ok |
| `1673` | Mena Creek State School | ok | ok | ok |
| `1674` | Grand Avenue State School | ok | ok | ok |
| `1675` | Virginia State School | ok | ok | ok |
| `1676` | Laidley District State School | ok | ok | ok |
| `1678` | Musgrave Hill State School | ok | ok | ok |
| `1679` | Birdsville State School | ok | ok | ok |
| `168` | Kilkivan State School | ok | ok | ok |
| `1689` | Balaclava State School | ok | ok | ok |
| `1690` | Salisbury State School | ok | ok | ok |
| `1691` | Collinsville State School | ok | ok | ok |
| `1699` | Calamvale Community College | ok | ok | ok |
| `17` | Bulimba State School | ok | ok | ok |
| `170` | Fernvale State School | ok | ok | ok |
| `1704` | Pozieres State School | partial | partial | partial |
| `1707` | Kia-Ora State School | partial | partial | partial |
| `171` | Clare State School | ok | ok | ok |
| `1711` | Maroochydore State School | ok | ok | ok |
| `1712` | Peregian Springs State School | ok | ok | ok |
| `1714` | The Summit State School | ok | ok | ok |
| `1719` | Amamoor State School | ok | partial | partial |
| `172` | Clinton State School | ok | ok | ok |
| `1721` | Isabella State School | ok | ok | ok |
| `1722` | Chevallum State School | partial | partial | partial |
| `1723` | Injune P-10 State School | ok | ok | ok |
| `1724` | Wamuran State School | ok | ok | ok |
| `1725` | Narangba Valley State School | ok | ok | ok |
| `1726` | Forest Lake State High School | ok | ok | ok |
| `173` | Comet State School | ok | ok | ok |
| `1730` | Bartle Frere State School | ok | ok | ok |
| `1732` | Clarendon State School | ok | ok | ok |
| `1733` | Meridan State College | ok | ok | ok |
| `1735` | Nobby State School | ok | ok | ok |
| `1739` | Moore Park Beach State School | ok | ok | ok |
| `1741` | Norfolk Village State School | ok | ok | ok |
| `1744` | Pacific Pines State School | ok | ok | ok |
| `1745` | Pacific Pines State High School | ok | ok | ok |
| `1746` | Yarrilee State School | ok | ok | ok |
| `175` | Noosaville State School | ok | ok | ok |
| `1751` | Fairview Heights State School | ok | ok | ok |
| `1752` | Gaven State School | ok | ok | ok |
| `1753` | Moreton Downs State School | ok | ok | ok |
| `1754` | Sandy Strait State School | ok | ok | ok |
| `1755` | Urandangi State School | partial | partial | failed |
| `1758` | El Arish State School | ok | partial | partial |
| `1759` | Varsity College | ok | ok | ok |
| `176` | Millmerran State School | ok | ok | ok |
| `1765` | Wynnum West State School | ok | ok | ok |
| `1768` | Bellenden Ker State School | ok | ok | ok |
| `177` | Cooktown State School | ok | ok | ok |
| `1777` | Toobanna State School | ok | ok | ok |
| `1779` | Dundula State School | partial | ok | ok |
| `178` | Georgetown State School | partial | ok | ok |
| `1780` | Koumala State School | ok | ok | ok |
| `1786` | Rockville State School | ok | ok | ok |
| `1789` | Churchill State School | ok | ok | ok |
| `179` | Meringandan State School | ok | ok | ok |
| `1798` | Bay View State School | ok | ok | ok |
| `18` | Bundaberg Central State School | ok | ok | ok |
| `180` | Jinibara State School | ok | ok | ok |
| `1803` | Morningside State School | ok | ok | ok |
| `1806` | Carmila State School | ok | ok | ok |
| `1809` | Julatten State School | ok | ok | ok |
| `181` | Tewantin State School | ok | ok | ok |
| `1812` | Freshwater State School | ok | ok | ok |
| `1818` | Mooloolaba State School | ok | ok | ok |
| `182` | Wallumbilla State School | ok | ok | ok |
| `1822` | Biloela State School | ok | ok | ok |
| `183` | Petrie State School | ok | ok | ok |
| `1831` | Monto State School | ok | ok | ok |
| `1836` | Bundaberg West State School | ok | ok | ok |
| `1839` | Goovigen State School | ok | ok | ok |
| `184` | Nebo State School | ok | ok | ok |
| `1840` | Thangool State School | ok | ok | ok |
| `1844` | Wellers Hill State School | ok | ok | ok |
| `1849` | Hannaford State School | partial | ok | ok |
| `185` | Charleville State School | ok | ok | ok |
| `1853` | Slade Point State School | ok | ok | ok |
| `1854` | Camp Hill State Infants and Primary School | ok | ok | ok |
| `1855` | Victoria Park State School | ok | ok | ok |
| `1856` | Waterford West State School | ok | ok | ok |
| `1858` | Hercules Road State School | — | ok | ok |
| `186` | Ashgrove State School | ok | ok | ok |
| `1862` | Kirwan State School | ok | ok | ok |
| `1863` | Norris Road State School | ok | ok | ok |
| `1864` | Patricks Road State School | ok | ok | ok |
| `1865` | Riverview State School | ok | ok | ok |
| `1866` | Algester State School | ok | ok | ok |
| `1867` | Berrinba East State School | ok | ok | ok |
| `1868` | Currimundi State School | ok | ok | ok |
| `1869` | Springwood Central State School | ok | ok | ok |
| `187` | Begonia State School | ok | ok | ok |
| `1870` | Rasmussen State School | — | ok | ok |
| `1871` | Ashmore State School | ok | ok | ok |
| `1872` | Chapel Hill State School | ok | ok | ok |
| `1873` | Burnside State School | ok | ok | ok |
| `1875` | Marsden State School | ok | ok | ok |
| `1876` | Eagleby South State School | ok | ok | ok |
| `1877` | Undurba State School | — | ok | ok |
| `1878` | Kruger State School | ok | ok | ok |
| `1883` | Fitzgerald State School | ok | ok | ok |
| `1884` | Deception Bay North State School | ok | ok | ok |
| `1885` | Warrigal Road State School | ok | ok | ok |
| `1886` | Rochedale South State School | ok | ok | ok |
| `1887` | Hilder Road State School | ok | ok | ok |
| `1888` | Buddina State School | ok | ok | ok |
| `1889` | Sunnybank Hills State School | ok | ok | ok |
| `1890` | Miami State School | ok | ok | ok |
| `1891` | Blackwater North State School | ok | ok | ok |
| `1892` | Albany Hills State School | ok | ok | ok |
| `1893` | Tropical North Learning Academy - Trinity Beach State School | ok | ok | ok |
| `1897` | Forrest Beach State School | partial | partial | ok |
| `1898` | Coppabella State School | ok | ok | ok |
| `1899` | Robertson State School | ok | ok | ok |
| `19` | Bundamba State School | ok | ok | ok |
| `190` | Albany Creek State School | ok | ok | ok |
| `1900` | Darling Heights State School | ok | ok | ok |
| `1901` | Avoca State School | ok | ok | ok |
| `1902` | Woree State School | ok | ok | ok |
| `1903` | Caboolture East State School | ok | ok | ok |
| `1904` | Emerald North State School | ok | ok | ok |
| `1905` | Middlemount Community School | ok | ok | ok |
| `1906` | Mount Warren Park State School | ok | ok | ok |
| `1907` | Cranbrook State School | ok | ok | ok |
| `1908` | Moranbah East State School | ok | ok | ok |
| `1909` | Coombabah State School | ok | ok | ok |
| `191` | Dayboro State School | ok | ok | ok |
| `1910` | Strathpine West State School | ok | ok | ok |
| `1912` | Kin Kora State School | ok | ok | ok |
| `1914` | Mount Archer State School | ok | ok | ok |
| `1915` | Birkdale South State School | ok | ok | ok |
| `1916` | Shailer Park State School | ok | ok | ok |
| `1917` | Sunshine Beach State School | ok | ok | ok |
| `1918` | Glenden State School | ok | partial | partial |
| `1919` | Mistake Creek State School | partial | ok | ok |
| `192` | MacGregor State School | ok | ok | ok |
| `1920` | Golden Beach State School | ok | ok | ok |
| `1921` | Tannum Sands State School | ok | ok | ok |
| `1922` | Browns Plains State School | ok | ok | ok |
| `1923` | Elanora State School | ok | ok | ok |
| `1924` | Chatswood Hills State School | ok | ok | ok |
| `1925` | Bellevue Park State School | ok | ok | ok |
| `1926` | Tieri State School | ok | ok | ok |
| `1927` | Coolnwynpin State School | ok | ok | ok |
| `1928` | Crestmead State School | ok | ok | ok |
| `1929` | Helensvale State School | ok | ok | ok |
| `193` | Granville State School | ok | ok | ok |
| `1930` | Withcott State School | ok | ok | ok |
| `1931` | Springbrook State School | ok | ok | ok |
| `1936` | Vienna Woods State School | ok | ok | ok |
| `1937` | Kimberley Park State School | ok | ok | ok |
| `1938` | Karalee State School | ok | ok | ok |
| `1939` | Bucasia State School | ok | ok | ok |
| `195` | Robina State High School | ok | ok | ok |
| `1954` | Yugumbir State School | ok | ok | ok |
| `1955` | Rainbow Beach State School | ok | ok | ok |
| `1956` | Collingwood Park State School | ok | ok | ok |
| `1957` | Northview State School | ok | ok | ok |
| `1958` | Kurwongbah State School | ok | ok | ok |
| `1959` | MacLeay Island State School | ok | ok | ok |
| `196` | Cambooya State School | ok | ok | ok |
| `1960` | Kelso State School | ok | ok | ok |
| `1961` | Beachmere State School | ok | ok | ok |
| `1962` | Hamilton Island State School | ok | partial | partial |
| `1963` | Alexandra Bay State School | ok | ok | ok |
| `1966` | Burrowes State School | ok | ok | ok |
| `1967` | Caningeraba State School | ok | ok | ok |
| `1968` | Kuluin State School | ok | ok | ok |
| `1969` | Middle Park State School | ok | ok | ok |
| `1970` | Oxenford State School | ok | ok | ok |
| `1971` | Waraburra State School | ok | ok | ok |
| `1972` | William Duncan State School | ok | ok | ok |
| `1974` | Eagleby State School | ok | ok | ok |
| `1975` | Mount Fox State School | ok | ok | ok |
| `1977` | Rossville State School | partial | ok | ok |
| `1978` | White Rock State School | ok | ok | ok |
| `1979` | Port Douglas State School | ok | ok | ok |
| `198` | Mount Gravatt State School | ok | ok | ok |
| `1980` | Whitfield State School | ok | ok | ok |
| `1981` | Boronia Heights State School | ok | ok | ok |
| `1982` | Robina State School | ok | ok | ok |
| `1983` | Agnes Water State School | ok | ok | ok |
| `1985` | Morayfield East State School | ok | ok | ok |
| `1986` | Hilliard State School | ok | ok | ok |
| `1987` | Kawungan State School | ok | ok | ok |
| `1988` | Dakabin State School | ok | ok | ok |
| `1989` | Banksia Beach State School | ok | ok | ok |
| `199` | Esk State School | ok | ok | ok |
| `1990` | Windaroo State School | ok | ok | ok |
| `1991` | Pacific Paradise State School | ok | ok | ok |
| `1992` | Taranganba State School | ok | ok | ok |
| `1993` | Worongary State School | ok | ok | ok |
| `1994` | Tullawong State School | ok | ok | ok |
| `1996` | Regents Park State School | ok | ok | ok |
| `1997` | Arundel State School | ok | ok | ok |
| `1998` | Forest Lake State School | ok | ok | ok |
| `1999` | Mountain Creek State School | ok | ok | ok |
| `20` | Calliope State School | ok | ok | ok |
| `2002` | Mossman State High School | ok | ok | ok |
| `2003` | Brisbane State High School | ok | ok | ok |
| `2004` | Bundaberg State High School | ok | ok | ok |
| `2005` | Cairns State High School | ok | ok | ok |
| `2006` | Charters Towers State High School | ok | ok | ok |
| `2007` | Gympie State High School | ok | ok | ok |
| `2008` | Ayr State High School | ok | ok | ok |
| `2009` | Mackay State High School | ok | ok | ok |
| `201` | Tallebudgera State School | ok | ok | ok |
| `2010` | Mount Morgan State High School | ok | ok | ok |
| `2011` | Rockhampton State High School | ok | ok | ok |
| `2013` | Toowoomba State High School | ok | ok | ok |
| `2015` | Warwick State High School | ok | ok | ok |
| `2017` | Aldridge State High School | ok | ok | ok |
| `2019` | Bundaberg North State High School | ok | ok | ok |
| `202` | Lakeland State School | ok | ok | ok |
| `2020` | Maryborough State High School | ok | ok | ok |
| `2021` | Wynnum State High School | ok | ok | ok |
| `2023` | Craigslea State High School | — | ok | ok |
| `2024` | Milpera State High School | ok | ok | ok |
| `2025` | Cavendish Road State High School | ok | ok | ok |
| `2027` | Ingham State High School | ok | ok | ok |
| `2028` | Glenmore State High School | ok | ok | ok |
| `2030` | Gladstone State High School | ok | ok | ok |
| `2031` | Nambour State College | — | ok | ok |
| `2033` | Dalby State High School | ok | ok | ok |
| `2034` | Indooroopilly State High School | ok | ok | ok |
| `2037` | Southport State High School | ok | ok | ok |
| `2038` | Harristown State High School | ok | ok | ok |
| `2039` | Kedron State High School | ok | ok | ok |
| `2040` | Mitchelton State High School | ok | ok | ok |
| `2041` | North Rockhampton State High School | ok | ok | ok |
| `2043` | Balmoral State High School | ok | ok | ok |
| `2044` | Kingaroy State High School | ok | ok | ok |
| `2045` | Redcliffe State High School | ok | ok | ok |
| `2046` | Keebra Park State High School | ok | ok | ok |
| `2047` | Sandgate District State High School | ok | ok | ok |
| `2048` | Wavell State High School | ok | ok | ok |
| `2049` | Pimlico State High School | ok | ok | ok |
| `2051` | Atherton State High School | ok | ok | ok |
| `2052` | Murgon State High School | ok | ok | ok |
| `2053` | The Gap State High School | ok | ok | ok |
| `2054` | Yeronga State High School | ok | ok | ok |
| `2055` | Corinda State High School | failed | failed | — |
| `2056` | Mount Gravatt State High School | ok | ok | ok |
| `2057` | Trinity Bay State High School | ok | ok | ok |
| `2058` | Mareeba State High School | ok | ok | ok |
| `2059` | Mansfield State High School | ok | ok | ok |
| `206` | Jericho State School | ok | ok | ok |
| `2061` | Everton Park State High School | ok | ok | ok |
| `2062` | Lockyer District State High School | ok | ok | ok |
| `2063` | Isis District State High School | ok | ok | ok |
| `2064` | Stanthorpe State High School | ok | ok | ok |
| `2065` | Bowen State High School | ok | ok | ok |
| `2066` | Caboolture State High School | ok | ok | ok |
| `2067` | Malanda State High School | ok | ok | ok |
| `2068` | Charleville State High School | ok | ok | ok |
| `2069` | Ipswich State High School | ok | ok | ok |
| `207` | Brisbane Central State School | ok | ok | ok |
| `2070` | Cleveland District State High School | ok | ok | ok |
| `2076` | Aspley State High School | ok | ok | ok |
| `2077` | Coorparoo Secondary College | ok | ok | ok |
| `2078` | Aviation High | ok | ok | ok |
| `208` | Port Curtis Road State School | ok | ok | ok |
| `2080` | Sunnybank State High School | ok | ok | ok |
| `2083` | Beaudesert State High School | ok | ok | ok |
| `2084` | Beenleigh State High School | ok | ok | ok |
| `2085` | Biloela State High School | ok | ok | ok |
| `2086` | Miami State High School | ok | ok | ok |
| `2087` | Chinchilla State High School | ok | ok | ok |
| `2088` | Noosa District State High School | ok | ok | ok |
| `2089` | Burnett State College | ok | ok | ok |
| `2090` | Proserpine State High School | ok | ok | ok |
| `2091` | Clontarf Beach State High School | ok | ok | ok |
| `2092` | Goondiwindi State High School | ok | ok | ok |
| `2093` | Hervey Bay State High School | ok | ok | ok |
| `2094` | Home Hill State High School | ok | ok | ok |
| `2095` | Kepnock State High School | ok | ok | ok |
| `2096` | Mackay North State High School | ok | ok | ok |
| `2097` | Maroochydore State High School | ok | ok | ok |
| `2098` | Monto State High School | ok | ok | ok |
| `2099` | Oakey State High School | ok | ok | ok |
| `21` | Clermont State School | ok | ok | ok |
| `2100` | Townsville State High School | ok | ok | ok |
| `2101` | Sarina State High School | ok | ok | ok |
| `2102` | Pine Rivers State High School | ok | ok | ok |
| `2103` | Tully State High School | ok | ok | ok |
| `2104` | Brisbane Bayside State College | ok | ok | ok |
| `2105` | Boonah State High School | ok | ok | ok |
| `2106` | Gordonvale State High School | ok | ok | ok |
| `2107` | Deception Bay State High School | ok | ok | ok |
| `2108` | Sunshine Beach State High School | ok | ok | ok |
| `2109` | Beerwah State High School | ok | ok | ok |
| `211` | Northern Beaches State High School | ok | ok | ok |
| `2110` | Urangan State High School | ok | ok | ok |
| `2111` | Clifton State High School | ok | ok | ok |
| `2112` | Longreach State High School | ok | ok | ok |
| `2116` | Caloundra State High School | ok | ok | ok |
| `2117` | Mirani State High School | ok | ok | ok |
| `2118` | Bracken Ridge State High School | — | ok | ok |
| `2119` | Pittsworth State High School | ok | ok | ok |
| `212` | West End State School | ok | ok | ok |
| `2120` | Heatley Secondary College | ok | ok | ok |
| `2121` | Centenary Heights State High School | ok | ok | ok |
| `2122` | Emerald State High School | ok | ok | ok |
| `2123` | Yeppoon State High School | ok | ok | ok |
| `2124` | MacGregor State High School | ok | ok | ok |
| `2125` | Holland Park State High School | ok | ok | ok |
| `2128` | Woodridge State High School | ok | ok | ok |
| `2129` | Palm Beach-Currumbin State High School | ok | ok | ok |
| `213` | Halifax State School | partial | ok | ok |
| `2130` | Bundamba State Secondary College | ok | ok | ok |
| `2131` | Gin Gin State High School | ok | ok | ok |
| `2132` | Kenmore State High School | ok | ok | ok |
| `2133` | Kilcoy State High School | ok | ok | ok |
| `2134` | Blackwater State High School | ok | ok | ok |
| `2135` | Moranbah State High School | ok | ok | ok |
| `2136` | Moura State High School | ok | ok | ok |
| `2137` | James Nash State High School | ok | ok | ok |
| `2139` | Kingston State College | ok | ok | ok |
| `2140` | Springwood State High School | ok | ok | ok |
| `2142` | Dakabin State High School | ok | ok | ok |
| `2143` | St George State High School | ok | ok | ok |
| `2144` | Miles State High School | ok | ok | ok |
| `2145` | Burnside State High School | ok | ok | ok |
| `2146` | Kirwan State High School | ok | ok | ok |
| `2147` | Merrimac State High School | ok | ok | ok |
| `2148` | Ferny Grove State High School | ok | ok | ok |
| `2149` | Shailer Park State High School | ok | ok | ok |
| `215` | Charters Towers Central State School | ok | ok | ok |
| `2150` | Benowa State High School | ok | ok | ok |
| `2151` | Rosewood State High School | ok | ok | ok |
| `2152` | Toolooa State High School | ok | ok | ok |
| `2153` | Loganlea State High School | ok | ok | ok |
| `2154` | Morayfield State High School | ok | ok | ok |
| `2155` | Albany Creek State High School | ok | ok | ok |
| `2156` | Dysart State High School | ok | ok | ok |
| `2157` | Nanango State High School | ok | ok | ok |
| `2158` | Rochedale State High School | ok | ok | ok |
| `2159` | Tropical North Learning Academy - Smithfield State High School | ok | ok | ok |
| `216` | Tinana State School | ok | ok | ok |
| `2160` | Lowood State High School | ok | ok | ok |
| `2161` | Mabel Park State High School | ok | ok | ok |
| `2162` | Woree State High School | ok | ok | ok |
| `2163` | Laidley State High School | ok | ok | ok |
| `2164` | Browns Plains State High School | ok | ok | ok |
| `2165` | Coolum State High School | ok | ok | ok |
| `2166` | Coombabah State High School | ok | ok | partial |
| `2167` | Runcorn State High School | ok | ok | ok |
| `2168` | Pioneer State High School | ok | ok | ok |
| `2169` | Nerang State High School | ok | ok | ok |
| `217` | Mungar State School | partial | ok | ok |
| `2171` | Collinsville State High School | ok | ok | ok |
| `2172` | Thuringowa State High School | ok | ok | ok |
| `2173` | Bray Park State High School | ok | ok | ok |
| `2174` | Redbank Plains State High School | ok | ok | ok |
| `2175` | Alexandra Hills State High School | ok | ok | ok |
| `2176` | Marsden State High School | ok | ok | ok |
| `2177` | Maleny State High School | ok | ok | ok |
| `2178` | Wellington Point State High School | ok | ok | ok |
| `2179` | Toogoolawah State High School | ok | ok | ok |
| `218` | Nerang State School | ok | ok | ok |
| `2181` | Bribie Island State High School | ok | ok | ok |
| `2182` | Capella State High School | ok | ok | ok |
| `2183` | Elanora State High School | ok | ok | ok |
| `2184` | Helensvale State High School | ok | ok | ok |
| `2185` | Clermont State High School | ok | ok | ok |
| `2186` | William Ross State High School | ok | ok | ok |
| `2187` | Park Ridge State High School | ok | ok | ok |
| `2188` | Tullawong State High School | ok | ok | ok |
| `2189` | Windaroo Valley State High School | ok | ok | ok |
| `219` | Coorparoo State School | ok | ok | ok |
| `2190` | Mountain Creek State High School | ok | ok | ok |
| `22` | Cleveland State School | ok | ok | ok |
| `222` | Eulo State School | ok | ok | ok |
| `223` | Buderim Mountain State School | ok | ok | ok |
| `224` | Tivoli State School | ok | ok | partial |
| `225` | Warwick East State School | ok | ok | ok |
| `226` | Belmont State School | ok | ok | ok |
| `2265` | Tamborine Mountain State High School | ok | ok | ok |
| `227` | Ferny Grove State School | ok | ok | ok |
| `228` | Newmarket State School | ok | ok | ok |
| `2282` | Chancellor State College | ok | ok | ok |
| `229` | Redland Bay State School | ok | ok | ok |
| `2294` | Brisbane Youth Education and Training Centre | partial | partial | partial |
| `23` | Ormiston State School | ok | ok | ok |
| `231` | Tannum Sands State High School | ok | ok | ok |
| `232` | Healy State School | ok | ok | ok |
| `2323` | Flagstone State Community College | ok | ok | ok |
| `2324` | North Lakes State College | ok | ok | ok |
| `234` | Victoria Point State High School | ok | ok | ok |
| `2340` | Upper Coomera State College | ok | ok | ok |
| `2345` | Clover Hill State School | ok | ok | ok |
| `235` | Edge Hill State School | ok | ok | ok |
| `236` | St Helens State School | ok | ok | ok |
| `237` | Deception Bay State School | ok | ok | ok |
| `2376` | Townsville Community Learning Centre - A State Special School | ok | ok | ok |
| `238` | Prenzlau State School | partial | partial | partial |
| `24` | Condamine State School | ok | partial | partial |
| `240` | Palm Beach State School | ok | ok | ok |
| `2409` | Kelvin Grove State College | ok | ok | ok |
| `241` | Homestead State School | ok | ok | ok |
| `2410` | Whites Hill State College | ok | ok | ok |
| `242` | Lowood State School | ok | ok | ok |
| `244` | Chinchilla State School | ok | ok | ok |
| `245` | Thornton State School | ok | ok | ok |
| `247` | Silkstone State School | ok | ok | ok |
| `25` | Acacia Ridge State School | ok | ok | ok |
| `250` | Ferny Hills State School | ok | ok | ok |
| `254` | Herberton State School | ok | ok | ok |
| `264` | Manly West State School | — | — | ok |
| `265` | Minimbah State School | ok | ok | ok |
| `266` | Dingo State School | ok | ok | ok |
| `267` | Mount Crosby State School | ok | ok | ok |
| `27` | Mitchell State School | ok | ok | ok |
| `271` | Tarampa State School | ok | ok | ok |
| `273` | Wellington Point State School | ok | ok | ok |
| `274` | Aurukun State School | partial | partial | ok |
| `275` | Zillmere State School | ok | ok | ok |
| `276` | Jamboree Heights State School | ok | ok | ok |
| `277` | Kalkie State School | ok | ok | ok |
| `278` | Carbrook State School | ok | ok | ok |
| `279` | Kolan South State School | ok | ok | ok |
| `28` | Dalby State School | ok | ok | ok |
| `281` | Northgate State School | ok | ok | ok |
| `284` | Mount Cotton State School | — | ok | ok |
| `285` | Walloon State School | ok | ok | ok |
| `286` | Payne Road State School | ok | ok | ok |
| `287` | The Willows State School | ok | ok | ok |
| `289` | Cunnamulla P-12 State School | ok | ok | ok |
| `29` | Ramsay State School | partial | partial | ok |
| `291` | Mornington Island State School | partial | partial | partial |
| `292` | Windera State School | partial | partial | partial |
| `293` | Crow's Nest State School | ok | ok | ok |
| `294` | Minden State School | ok | ok | ok |
| `296` | Ascot State School | ok | ok | ok |
| `297` | Gowrie State School | ok | ok | ok |
| `298` | Gin Gin State School | ok | ok | ok |
| `299` | Blackall State School | ok | ok | partial |
| `3` | Allora P-10 State School | ok | ok | ok |
| `300` | Mount Larcom State School | ok | partial | partial |
| `3001` | Logan City Special School | ok | ok | ok |
| `3002` | Rosella Park School | ok | ok | ok |
| `3003` | Burdekin School | ok | ok | ok |
| `3004` | Mount Isa Special School | ok | ok | ok |
| `3005` | Mitchelton Special School | ok | ok | ok |
| `3007` | Gympie Special School | ok | ok | ok |
| `3009` | Redcliffe Special School | ok | ok | ok |
| `301` | Edens Landing State School | ok | ok | ok |
| `3010` | Rockhampton Special School | ok | ok | ok |
| `3011` | Pine Rivers Special School | ok | ok | ok |
| `3012` | Mackenzie State Special School | ok | ok | ok |
| `3014` | Western Suburbs State Special School | ok | ok | ok |
| `3015` | Ipswich West Special School | ok | ok | ok |
| `3017` | Maryborough Special School | — | — | ok |
| `3018` | Ipswich Special School | ok | ok | ok |
| `3025` | Darling Point Special School | — | — | ok |
| `3026` | Southport Special School | ok | ok | ok |
| `3029` | Bundaberg Special School | ok | ok | ok |
| `303` | Townsville South State School | ok | ok | ok |
| `3031` | Aspley Special School | ok | ok | ok |
| `3032` | Toowoomba West Special School | ok | ok | ok |
| `3033` | Redland District Special School | ok | ok | ok |
| `3034` | Goodna Special School | ok | ok | ok |
| `3036` | Queensland Pathways State College | ok | ok | ok |
| `3038` | Rockhampton North Special School | ok | ok | ok |
| `3039` | Nambour Special School | ok | ok | ok |
| `304` | Muttaburra State School | ok | ok | ok |
| `3040` | Kuraby Special School | ok | ok | ok |
| `3042` | Woody Point Special School | ok | ok | ok |
| `3043` | Currumbin Community Special School | ok | ok | ok |
| `3045` | Caboolture Special School | ok | ok | ok |
| `3049` | Mudgeeraba Special School | ok | ok | ok |
| `305` | Heatley State School | ok | ok | ok |
| `3051` | Beenleigh Special School | ok | ok | ok |
| `3054` | Currimundi Special School | ok | ok | ok |
| `3055` | Calamvale Special School | ok | ok | ok |
| `3056` | Millenba | ok | ok | ok |
| `3057` | Hervey Bay Special School | ok | ok | ok |
| `3066` | Claremont Special School | ok | ok | ok |
| `3077` | Geebung Special School | ok | ok | ok |
| `3078` | Sunnybank Special School | ok | ok | ok |
| `3082` | Mackay District Special School | ok | ok | ok |
| `3084` | Nursery Road State Special School | ok | ok | ok |
| `3085` | Red Hill Special School | ok | ok | ok |
| `3087` | Clifford Park Special School | ok | ok | ok |
| `3088` | Mount Ommaney Special School | ok | ok | ok |
| `309` | Mooloolah State School | ok | ok | ok |
| `31` | Drayton State School | ok | ok | ok |
| `310` | Eton State School | ok | ok | ok |
| `3102` | Queensland Children's Hospital School | partial | failed | failed |
| `311` | Brookstead State School | ok | ok | partial |
| `312` | Aramac State School | ok | ok | ok |
| `313` | Glenella State School | ok | ok | ok |
| `3140` | Narbethong State Special School | ok | ok | ok |
| `316` | Blenheim State School | partial | partial | partial |
| `3160` | Cleveland Education and Training Centre | partial | partial | partial |
| `317` | Back Plains State School | ok | ok | ok |
| `318` | Dalveen State School | ok | ok | ok |
| `319` | Burnett Heads State School | ok | ok | ok |
| `32` | Coowonga State School | partial | partial | partial |
| `320` | Marburg State School | partial | ok | ok |
| `324` | Macknade State School | ok | ok | ok |
| `329` | Lawnton State School | ok | ok | ok |
| `33` | Hendra State School | partial | ok | ok |
| `330` | Doomadgee State School | partial | partial | ok |
| `331` | Oakleigh State School | ok | ok | ok |
| `333` | Boonah State School | ok | ok | ok |
| `334` | Greenvale State School | partial | partial | partial |
| `336` | Ormeau State School | ok | ok | ok |
| `337` | Glenview State School | ok | ok | ok |
| `339` | Bray Park State School | ok | ok | ok |
| `34` | Eight Mile Plains State School | ok | ok | ok |
| `341` | Miles State School | ok | ok | ok |
| `342` | Duaringa State School | partial | partial | ok |
| `343` | Kalbar State School | ok | ok | ok |
| `344` | Bluff State School | ok | ok | ok |
| `345` | Howard State School | ok | ok | ok |
| `349` | Landsborough State School | ok | ok | ok |
| `35` | Enoggera State School | ok | ok | ok |
| `350` | Woongarra State School | ok | ok | ok |
| `352` | Camira State School | ok | ok | ok |
| `353` | Walkerston State School | ok | ok | ok |
| `354` | Emerald State School | ok | ok | ok |
| `355` | Currajong State School | ok | ok | ok |
| `356` | Mabel Park State School | ok | ok | ok |
| `357` | Augathella State School | ok | ok | ok |
| `358` | Springwood Road State School | — | ok | ok |
| `359` | Harris Fields State School | ok | ok | ok |
| `36` | Fig Tree Pocket State School | ok | ok | ok |
| `360` | Normanton State School | ok | ok | ok |
| `3601` | Cairns School of Distance Education | partial | partial | partial |
| `3602` | Charleville School of Distance Education | partial | partial | partial |
| `3604` | Mount Isa School of the Air | partial | partial | partial |
| `3605` | Brisbane School of Distance Education | partial | partial | partial |
| `361` | Two Mile State School | ok | ok | ok |
| `3610` | Charters Towers School of Distance Education | partial | partial | partial |
| `3611` | Longreach School of Distance Education | partial | partial | partial |
| `3612` | Capricornia (Emerald Campus) School of Distance Education | partial | partial | partial |
| `366` | Ipswich West State School | ok | ok | ok |
| `368` | Southport State School | ok | ok | ok |
| `369` | Caboolture State School | ok | ok | ok |
| `370` | Woodford State School | ok | ok | ok |
| `371` | Kedron State School | ok | ok | ok |
| `372` | Yuleba State School | partial | partial | partial |
| `373` | Pittsworth State School | ok | ok | ok |
| `377` | Mount Samson State School | ok | ok | ok |
| `378` | McDowall State School | ok | ok | ok |
| `379` | Bwgcolman Community School | ok | ok | ok |
| `38` | Albert State School | ok | ok | ok |
| `381` | Mount Alford State School | partial | partial | ok |
| `383` | Ma Ma Creek State School | partial | partial | ok |
| `386` | Warra State School | ok | ok | ok |
| `387` | Bauhinia State School | ok | ok | ok |
| `388` | Hughenden State School | ok | ok | ok |
| `39` | Woongoolba State School | ok | ok | ok |
| `390` | Hatton Vale State School | ok | ok | ok |
| `392` | Denison State School | ok | ok | ok |
| `393` | Benaraby State School | ok | ok | ok |
| `394` | Wilsonton State School | ok | ok | ok |
| `395` | Weir State School | ok | ok | ok |
| `396` | Blackwater State School | ok | ok | ok |
| `399` | Crawford State School | partial | partial | ok |
| `4` | Bald Hills State School | ok | ok | ok |
| `40` | Freestone State School | ok | partial | partial |
| `400` | Sharon State School | ok | ok | ok |
| `402` | Jindalee State School | ok | ok | ok |
| `403` | Valkyrie State School | partial | partial | ok |
| `405` | Alexandra Hills State School | ok | ok | ok |
| `407` | Gooburrum State School | ok | ok | ok |
| `409` | Thargomindah State School | partial | ok | partial |
| `41` | Gatton State School | ok | ok | ok |
| `410` | Capella State School | ok | ok | ok |
| `411` | Cloncurry State School P-12 | ok | ok | ok |
| `414` | Middle Ridge State School | ok | ok | ok |
| `415` | Kioma State School | ok | ok | ok |
| `416` | Wondall Heights State School | ok | ok | ok |
| `417` | Monkland State School | ok | ok | ok |
| `418` | Lundavra State School | partial | failed | failed |
| `419` | Pialba State School | ok | ok | ok |
| `42` | Gayndah State School | ok | ok | ok |
| `420` | Tresswell State School | failed | failed | failed |
| `422` | Pilton State School | ok | ok | ok |
| `425` | Bollon State School | ok | partial | ok |
| `43` | Nundah State School | ok | ok | ok |
| `430` | Alloway State School | partial | partial | ok |
| `436` | Mundingburra State School | ok | ok | ok |
| `437` | Texas P-10 State School | ok | ok | ok |
| `439` | Coningsby State School | partial | partial | partial |
| `44` | Gladstone Central State School | ok | ok | ok |
| `440` | Annandale State School | ok | ok | ok |
| `442` | Yeppoon State School | ok | ok | ok |
| `443` | Labrador State School | ok | ok | ok |
| `444` | Narangba Valley State High School | ok | ok | ok |
| `445` | Norville State School | ok | ok | ok |
| `449` | Karumba State School | ok | ok | ok |
| `45` | Goodna State School | ok | ok | ok |
| `450` | Ingham State School | ok | ok | ok |
| `451` | Ayr State School | ok | ok | ok |
| `452` | Bentley Park College | ok | ok | ok |
| `454` | Rocklea State School | partial | partial | partial |
| `455` | Ithaca Creek State School | ok | ok | ok |
| `456` | Woodcrest State College | ok | ok | ok |
| `457` | Pormpuraaw State School | ok | ok | ok |
| `458` | Wallangarra State School | ok | ok | partial |
| `46` | Goondiwindi State School | ok | ok | ok |
| `460` | Kowanyama State School | ok | partial | partial |
| `461` | Windorah State School | ok | ok | ok |
| `462` | Talara Primary College | ok | ok | ok |
| `464` | Mount Sylvia State School | ok | ok | ok |
| `465` | Mary Valley State College | ok | ok | ok |
| `466` | Brandon State School | partial | partial | partial |
| `467` | Pentland State School | ok | ok | ok |
| `468` | Wilsonton State High School | ok | ok | ok |
| `469` | North Arm State School | ok | ok | ok |
| `47` | Gracemere State School | ok | ok | ok |
| `470` | Homebush State School | ok | ok | ok |
| `471` | Flagstone State School | ok | ok | ok |
| `472` | Runcorn Heights State School | ok | ok | ok |
| `473` | Emu Park State School | ok | ok | ok |
| `474` | Anakie State School | ok | ok | ok |
| `475` | Scottville State School | partial | partial | partial |
| `476` | Woombye State School | ok | ok | ok |
| `478` | Winton State School | ok | ok | ok |
| `479` | Nashville State School | ok | ok | ok |
| `481` | Benowa State School | ok | ok | ok |
| `482` | Gympie East State School | ok | ok | ok |
| `483` | Cameron Downs State School | ok | ok | ok |
| `485` | Maryborough West State School | ok | ok | ok |
| `487` | Stafford State School | ok | ok | ok |
| `488` | Prairie State School | ok | ok | ok |
| `489` | Flagstone Creek State School | ok | ok | ok |
| `49` | Gympie Central State School | ok | ok | ok |
| `491` | Yandina State School | ok | ok | ok |
| `494` | Teelba State School | ok | ok | ok |
| `495` | Mount Whitestone State School | ok | ok | ok |
| `497` | Bundaberg East State School | ok | ok | ok |
| `498` | Townsville West State School | ok | ok | ok |
| `499` | Toowoomba East State School | ok | ok | ok |
| `50` | Gilston State School | ok | ok | ok |
| `501` | Mackay West State School | ok | ok | ok |
| `505` | Lockhart State School | partial | partial | ok |
| `506` | Dutton Park State School | ok | ok | ok |
| `507` | Mungallala State School | ok | ok | ok |
| `509` | Belgian Gardens State School | ok | ok | ok |
| `51` | One Mile State School | ok | ok | ok |
| `511` | Moonie State School | partial | partial | partial |
| `512` | Ashwell State School | ok | ok | ok |
| `514` | Junction Park State School | ok | ok | ok |
| `5147` | Spinifex State College - Mount Isa Education and Training Precinct | ok | ok | ok |
| `515` | Park Ridge State School | ok | ok | ok |
| `517` | Alpha State School | ok | ok | ok |
| `518` | Marian State School | ok | ok | ok |
| `5180` | Earnshaw State College | ok | ok | ok |
| `519` | Irvinebank State School | ok | ok | ok |
| `52` | Helidon State School | ok | ok | ok |
| `520` | Darlington State School | partial | partial | ok |
| `521` | Banana State School | ok | ok | ok |
| `522` | Torbanlea State School | ok | ok | ok |
| `523` | Forsayth State School | partial | ok | ok |
| `524` | Wyreema State School | ok | ok | ok |
| `525` | Morven State School | ok | ok | ok |
| `526` | Mount Morgan Central State School | ok | ok | ok |
| `527` | Innisfail State School | ok | ok | ok |
| `529` | Hampden State School | ok | ok | ok |
| `53` | Highfields State School | ok | ok | ok |
| `530` | Burketown State School | ok | ok | ok |
| `531` | Barcaldine Prep-12 State School | ok | ok | ok |
| `536` | Walkervale State School | ok | ok | ok |
| `537` | Jandowae Prep-10 State School | ok | ok | ok |
| `538` | Hambledon State School | ok | ok | ok |
| `5399` | Western Cape College | ok | ok | ok |
| `54` | Geham State School | ok | ok | ok |
| `540` | Bribie Island State School | ok | ok | ok |
| `541` | Hillview State School | ok | ok | ok |
| `544` | Glen Aplin State School | ok | partial | partial |
| `545` | Eimeo Road State School | ok | ok | ok |
| `546` | Sarina State School | ok | ok | ok |
| `547` | Wulguru State School | ok | ok | ok |
| `55` | Inglewood State School | ok | partial | partial |
| `551` | Milton State School | ok | ok | ok |
| `552` | Gogango State School | ok | partial | failed |
| `5534` | Capalaba State College | ok | ok | ok |
| `5553` | Burpengary Meadows State School | ok | ok | ok |
| `5554` | Stretton State College | ok | ok | ok |
| `5556` | Springfield Lakes State School | ok | ok | ok |
| `556` | Oonoonba State School | ok | ok | ok |
| `560` | Gympie West State School | ok | ok | ok |
| `5653` | Kawana Waters State College | ok | ok | ok |
| `566` | Canungra State School | ok | ok | ok |
| `5666` | Roma State College | ok | ok | ok |
| `568` | Childers State School | ok | ok | ok |
| `5684` | Queensland Academy for Science Mathematics and Technology | ok | ok | ok |
| `5685` | Queensland Academy for Creative Industries | ok | ok | ok |
| `5689` | Kuranda District State College | ok | ok | ok |
| `569` | Beerwah State School | ok | ok | ok |
| `57` | Bouldercombe State School | ok | ok | ok |
| `5700` | Park Lake State School | ok | ok | ok |
| `571` | Brassall State School | ok | ok | ok |
| `572` | Avondale State School | ok | ok | ok |
| `5726` | Tagai State College | ok | ok | ok |
| `5727` | Queensland Academy for Health Sciences | partial | partial | ok |
| `5730` | Coomera Springs State School | ok | ok | ok |
| `574` | Glenmore State School | ok | ok | ok |
| `575` | Ipswich East State School | ok | ok | ok |
| `576` | Richmond State School | ok | ok | ok |
| `577` | Tin Can Bay State School | ok | ok | ok |
| `579` | Theebine State School | ok | ok | ok |
| `58` | Gunalda State School | partial | ok | partial |
| `581` | Eidsvold State School | ok | ok | ok |
| `582` | Roadvale State School | partial | partial | partial |
| `583` | Laura State School | ok | ok | ok |
| `584` | Watson Road State School | ok | ok | ok |
| `585` | Indooroopilly State School | ok | ok | ok |
| `589` | Cannonvale State School | ok | ok | ok |
| `59` | Ipswich Central State School | ok | ok | ok |
| `590` | Serviceton South State School | ok | ok | ok |
| `591` | Abercorn State School | ok | ok | ok |
| `592` | Palmwoods State School | ok | ok | ok |
| `593` | Eatons Hill State School | ok | ok | ok |
| `595` | Boulia State School | partial | ok | partial |
| `598` | Airville State School | ok | partial | partial |
| `6` | Beenleigh State School | ok | ok | ok |
| `60` | Craigslea State School | ok | ok | ok |
| `601` | Burpengary State School | ok | ok | ok |
| `602` | Cooran State School | ok | ok | ok |
| `603` | Winfield State School | failed | failed | failed |
| `604` | Jimboomba State School | ok | ok | ok |
| `605` | Kallangur State School | ok | ok | ok |
| `606` | Clarke Creek State School | ok | ok | ok |
| `608` | Mackenzie State Primary School | ok | ok | ok |
| `61` | Ipswich North State School | ok | ok | ok |
| `610` | Aspley State School | ok | ok | ok |
| `612` | Bluewater State School | ok | ok | ok |
| `613` | Ropeley State School | partial | failed | failed |
| `6134` | Bounty Boulevard State School | ok | ok | ok |
| `6135` | Highland Reserve State School | ok | ok | ok |
| `6136` | Ormeau Woods State High School | ok | ok | ok |
| `614` | Greenslopes State School | ok | ok | ok |
| `615` | Woodstock State School | ok | partial | partial |
| `616` | Kippa-Ring State School | ok | ok | ok |
| `617` | Woorabinda State School | ok | ok | partial |
| `62` | Sunnybank State School | ok | ok | ok |
| `620` | Oakwood State School | ok | ok | ok |
| `621` | Harrisville State School | partial | partial | partial |
| `622` | Sunbury State School | ok | ok | ok |
| `628` | Victoria Plantation State School | partial | partial | ok |
| `629` | Tolga State School | ok | ok | ok |
| `63` | Isisford State School | partial | partial | ok |
| `633` | Wishart State School | ok | ok | ok |
| `637` | Bundaberg South State School | ok | ok | ok |
| `638` | Coolabunia State School | ok | ok | ok |
| `639` | Parramatta State School | ok | ok | ok |
| `64` | Jondaryan State School | partial | ok | partial |
| `640` | Maroon State School | ok | ok | ok |
| `6463` | Innisfail State College | ok | ok | ok |
| `647` | Woodridge North State School | ok | ok | ok |
| `649` | Jones Hill State School | ok | ok | ok |
| `65` | Biggera Waters State School | ok | ok | ok |
| `653` | Mareeba State School | ok | ok | ok |
| `658` | Mirani State School | ok | ok | ok |
| `660` | Mount Gravatt East State School | ok | ok | ok |
| `661` | Ingleside State School | ok | ok | ok |
| `663` | Mudgeeraba State School | ok | ok | ok |
| `666` | Biggenden State School | ok | ok | ok |
| `669` | Widgee State School | ok | ok | partial |
| `67` | Lakes Creek State School | ok | ok | ok |
| `670` | Keppel Sands State School | ok | partial | partial |
| `671` | Dalby South State School | — | ok | ok |
| `672` | Peachester State School | ok | ok | ok |
| `676` | Theodore State School | ok | ok | partial |
| `677` | Chelona State School | ok | ok | ok |
| `679` | Kilcoy State School | ok | ok | ok |
| `68` | Leyburn State School | ok | ok | partial |
| `681` | Beechmont State School | ok | ok | ok |
| `682` | Eudlo State School | ok | ok | ok |
| `683` | Delaneys Creek State School | ok | ok | ok |
| `687` | Clifton State School | ok | ok | ok |
| `69` | Logan Reserve State School | ok | ok | ok |
| `690` | Mount Mee State School | partial | partial | partial |
| `692` | Somerset Hills State School | ok | ok | ok |
| `695` | Greenbank State School | ok | ok | ok |
| `697` | Forest Hill State School | ok | ok | ok |
| `698` | Eumundi State School | ok | ok | ok |
| `6981` | Wynnum State School | ok | ok | ok |
| `70` | Loganholme State School | ok | ok | ok |
| `701` | Moffatdale State School | ok | ok | ok |
| `702` | Bargara State School | ok | ok | ok |
| `704` | Woodridge State School | ok | ok | ok |
| `708` | Marshall Road State School | ok | ok | ok |
| `709` | Gindie State School | partial | ok | ok |
| `71` | Mackay Central State School | ok | ok | ok |
| `710` | Kentville State School | partial | ok | partial |
| `711` | Longreach State School | ok | ok | ok |
| `7120` | Augusta State School | ok | ok | ok |
| `7121` | WoodLinks State School | ok | ok | ok |
| `7122` | Coomera Rivers State School | — | ok | ok |
| `7123` | Springfield Central State School | ok | ok | ok |
| `713` | Ilfracombe State School | ok | ok | ok |
| `7131` | Springfield Central State High School | — | — | ok |
| `714` | Camooweal State School | ok | ok | ok |
| `719` | Redbank State School | ok | ok | ok |
| `72` | Maryborough Central State School | ok | ok | ok |
| `720` | Pomona State School | ok | ok | ok |
| `721` | Richlands East State School | ok | ok | ok |
| `722` | Mundoo State School | ok | partial | partial |
| `726` | Eagle Junction State School | ok | ok | ok |
| `73` | Moggill State School | ok | ok | ok |
| `731` | North Eton State School | ok | ok | ok |
| `733` | Richmond Hill State School | ok | ok | ok |
| `734` | Cecil Plains State School | ok | ok | ok |
| `737` | Mount Nebo State School | ok | ok | ok |
| `739` | Blackbutt State School | ok | ok | ok |
| `74` | Osborne State School | ok | ok | ok |
| `740` | Gladstone West State School | ok | ok | ok |
| `746` | Mackay North State School | ok | ok | ok |
| `749` | Givelda State School | failed | failed | failed |
| `75` | Mount Perry State School | ok | partial | partial |
| `753` | Kindon State School | partial | ok | ok |
| `757` | Yorkeys Knob State School | ok | ok | ok |
| `7573` | Brightwater State School | ok | ok | ok |
| `7574` | Murrumba State Secondary College | ok | ok | ok |
| `7575` | Mango Hill State School | — | — | ok |
| `758` | Machans Beach State School | ok | ok | ok |
| `759` | Rosedale State School | ok | ok | ok |
| `76` | Murphy's Creek State School | ok | ok | ok |
| `760` | Walkamin State School | ok | partial | partial |
| `762` | Crescent Lagoon State School | ok | ok | ok |
| `77` | Nanango State School | ok | ok | ok |
| `770` | Glennie Heights State School | ok | ok | ok |
| `771` | Millaa Millaa State School | ok | ok | partial |
| `772` | Bracken Ridge State School | ok | ok | ok |
| `773` | Alligator Creek State School | ok | ok | ok |
| `775` | Currumbin Valley State School | ok | ok | ok |
| `776` | Montville State School | ok | ok | ok |
| `777` | Barkly Highway State School | ok | ok | ok |
| `779` | Proserpine State School | ok | ok | ok |
| `78` | Sherwood State School | ok | ok | ok |
| `781` | Bell State School | ok | ok | ok |
| `784` | Dunwich State School | ok | ok | ok |
| `785` | Numinbah Valley State School | ok | ok | ok |
| `787` | Kilcummin State School | partial | partial | partial |
| `7873` | Mackay Northern Beaches State High School | ok | ok | ok |
| `789` | Atherton State School | ok | ok | ok |
| `79` | Oxley State School | ok | ok | ok |
| `790` | Gordonvale State School | ok | ok | ok |
| `792` | Miriam Vale State School | ok | ok | ok |
| `798` | Jarvisfield State School | ok | ok | ok |
| `8` | Yeronga State School | ok | ok | ok |
| `80` | Petrie Terrace State School | ok | ok | ok |
| `8009` | Cape York Aboriginal Australian Academy | ok | ok | ok |
| `801` | Aitkenvale State School | ok | ok | ok |
| `802` | Wyandra State School | ok | ok | ok |
| `803` | Thulimbah State School | ok | ok | ok |
| `8044` | Pimpama State Secondary College | ok | ok | ok |
| `806` | Merinda State School | ok | ok | ok |
| `807` | Goondi State School | ok | ok | ok |
| `81` | Pimpama State School | ok | ok | ok |
| `810` | Feluga State School | partial | partial | partial |
| `813` | Arcadia Valley State School | ok | ok | ok |
| `815` | Bowenville State School | ok | ok | ok |
| `821` | Gundiah State School | ok | ok | ok |
| `825` | Gladstone South State School | ok | ok | ok |
| `831` | Pallara State School | ok | ok | ok |
| `837` | Depot Hill State School | ok | ok | ok |
| `84` | Gabbinbar State School | ok | ok | ok |
| `843` | Happy Valley State School | ok | ok | ok |
| `844` | Vale View State School | ok | ok | ok |
| `845` | Flying Fish Point State School | partial | partial | partial |
| `853` | Bunker's Hill State School | ok | ok | ok |
| `855` | Wellcamp State School | ok | ok | ok |
| `859` | Caloundra State School | ok | ok | ok |
| `86` | Peak Crossing State School | ok | ok | ok |
| `864` | Tingoora State School | ok | ok | ok |
| `866` | Chillagoe State School | partial | ok | ok |
| `867` | Millaroo State School | ok | ok | ok |
| `868` | Kennedy State School | ok | ok | ok |
| `869` | Veresdale Scrub State School | ok | ok | ok |
| `870` | Aloomba State School | ok | ok | ok |
| `871` | Murgon State School | ok | ok | ok |
| `873` | Hermit Park State School | ok | ok | ok |
| `877` | East Brisbane State School | ok | ok | ok |
| `878` | Mapleton State School | ok | ok | ok |
| `879` | Ubobo State School | failed | failed | failed |
| `88` | Redbank Plains State School | ok | ok | ok |
| `881` | Wolvi State School | partial | partial | partial |
| `882` | Lota State School | ok | ok | ok |
| `889` | Drillham State School | ok | ok | partial |
| `892` | Dagun State School | ok | partial | partial |
| `894` | Buranda State School | ok | ok | ok |
| `896` | Moranbah State School | ok | ok | ok |
| `899` | Bororen State School | partial | partial | ok |
| `902` | Harlin State School | ok | partial | partial |
| `906` | Bajool State School | partial | partial | partial |
| `908` | East Ayr State School | ok | ok | ok |
| `910` | Jundah State School | ok | partial | partial |
| `913` | Tamborine Mountain State School | ok | ok | ok |
| `915` | Chatsworth State School | ok | ok | ok |
| `917` | Glenmorgan State School | ok | ok | ok |
| `919` | Wowan State School | partial | ok | ok |
| `92` | Rolleston State School | partial | partial | partial |
| `922` | Parkhurst State School | ok | ok | ok |
| `923` | Kenmore State School | ok | ok | ok |
| `925` | Greenlands State School | ok | ok | ok |
| `926` | Norman Park State School | ok | ok | ok |
| `927` | Caravonica State School | ok | ok | ok |
| `9315` | Picnic Creek State School | ok | ok | ok |
| `9319` | Bellmere State School | ok | ok | ok |
| `932` | Moura State School | ok | ok | ok |
| `9322` | Bellbird Park State Secondary College | ok | ok | ok |
| `9324` | Pumicestone State School | ok | ok | ok |
| `933` | Stonehenge State School | ok | ok | ok |
| `9331` | Pimpama State Primary College | ok | ok | ok |
| `9334` | Gainsborough State School | ok | ok | ok |
| `9339` | Griffin State School | ok | ok | ok |
| `934` | Dunkeld State School | ok | ok | ok |
| `9340` | Highfields State Secondary College | ok | ok | ok |
| `939` | Goodwood State School | partial | ok | partial |
| `94` | Samford State School | ok | ok | ok |
| `940` | Frenchville State School | ok | ok | ok |
| `943` | New Farm State School | ok | ok | ok |
| `944` | Mount Garnet State School | ok | ok | ok |
| `945` | Torquay State School | ok | ok | ok |
| `947` | Wooroolin State School | partial | partial | partial |
| `948` | Vincent State School | ok | ok | ok |
| `950` | Dallarnil State School | partial | partial | partial |
| `952` | Bli Bli State School | ok | ok | ok |
| `953` | Elimbah State School | ok | ok | ok |
| `954` | Hebel State School | ok | ok | ok |
| `957` | Mourilyan State School | ok | ok | ok |
| `958` | Quinalow Prep-10 State School | ok | ok | ok |
| `959` | Durack State School | ok | ok | ok |
| `962` | Bullyard State School | partial | partial | partial |
| `965` | Sunset State School | ok | ok | ok |
| `966` | Bauple State School | partial | partial | partial |
| `967` | Yarraman State School | ok | ok | ok |
| `9676` | Burpengary State Secondary College | ok | ok | ok |
| `968` | Runcorn State School | ok | ok | ok |
| `97` | Dysart State School | ok | ok | ok |
| `975` | Raceview State School | ok | ok | ok |
| `976` | Greenmount State School | — | ok | partial |
| `978` | Harlaxton State School | ok | ok | ok |
| `9790` | Calliope State High School | partial | partial | ok |
| `980` | Linville State School | partial | partial | partial |
| `981` | Bloomsbury State School | ok | ok | partial |
| `983` | Park Avenue State School | ok | ok | ok |
| `989` | Cherbourg State School | ok | ok | ok |
| `99` | Daisy Hill State School | ok | ok | ok |
| `9916` | Deebing Heights State School | ok | ok | ok |
| `993` | Mutchilba State School | partial | ok | ok |
| `995` | Kingaroy State School | ok | ok | ok |
| `996` | Biboohra State School | ok | ok | ok |
| `9969` | Fernbrooke State School | ok | ok | ok |
| `A029` | Cairns State Special School | ok | ok | ok |
| `A068` | Yarrabilba State School | ok | ok | ok |
| `A069` | North Shore State School | ok | ok | ok |
| `A109` | Baringa State Primary School | ok | ok | ok |
| `A657` | Spring Mountain State School | ok | ok | ok |
| `A722` | Fortitude Valley State Secondary College | ok | partial | partial |
| `A787` | Mango Hill State Secondary College | partial | partial | ok |
| `A788` | Foxwell State Secondary College | ok | partial | partial |
| `A789` | Yarrabilba State Secondary College | partial | partial | ok |
| `A790` | Ripley Valley State School | ok | ok | ok |
| `A791` | Lee Street State Special School | ok | ok | ok |
| `A792` | Brisbane South State Secondary College | ok | ok | ok |
| `A797` | Ripley Valley State Secondary College | partial | partial | ok |
| `A905` | Palmview State Special School | ok | ok | ok |
| `A906` | Palmview State Secondary College | ok | ok | ok |
| `A907` | Palmview State Primary School | ok | ok | ok |
| `A908` | Baringa State Secondary College | ok | ok | ok |
| `A918` | Woogaroo Creek State School | ok | ok | ok |
| `B016` | Coomera State Special School | ok | ok | ok |
| `B017` | Everleigh State School | ok | ok | ok |
| `B018` | Nirimba State Primary School | ok | ok | ok |
| `B118` | Ripley Central State School | ok | partial | ok |
| `B119` | South Rock State School | ok | ok | ok |
| `B260` | Bellbird Park State School | — | ok | ok |
| `B261` | Scenic Shores State School | — | ok | ok |
| `B421` | Collingwood Park State Secondary College | — | — | ok |
| `B422` | Corymbia State School | — | — | ok |

## Failures grouped by cause

366 reports with issues, 675 issues total.

| Cause | Count | Examples |
|---|---:|---|
| class_sizes_table | 319 | `430 2023: class_sizes: expected 3 numeric cells in 'Year 4 – Year 6 20 18', got 2`<br />`274 2023: class_sizes: expected 3 numeric cells in 'Year 7 – Year 10 22 7', got 2`<br />`906 2023: class_sizes: expected 3 numeric cells in 'Year 4 – Year 6 18', got 1` |
| census_years_detection | 132 | `1129 2023: census_years: no year triple near Table 1`<br />`1129 2023: enrolments: census_years not detected; can't align columns`<br />`1129 2023: workforce: census_years not detected; can't align columns` |
| attendance_table | 99 | `3605 2023: overall_attendance: data row not found`<br />`3605 2023: attendance_by_year: Table 9 year-header row not found`<br />`2294 2023: overall_attendance: data row not found` |
| sda_table | 70 | `1508 2023: sda: expected 3 numeric cells in 'Short suspension 0', got 1`<br />`1508 2023: sda: expected 3 numeric cells in 'Long suspension 0', got 1`<br />`1508 2023: sda: expected 3 numeric cells in 'Exclusion 0', got 1` |
| other | 20 | `1508 2023: survey Table 3: no data rows parsed`<br />`1508 2023: survey Table 4: no data rows parsed`<br />`1508 2023: survey Table 5: no data rows parsed` |
| student_survey_table | 12 | `1508 2023: overall_attendance: expected 3 numbers in 'Overall attendance rate for students at this school 87% 84% DW', got 2`<br />`2055 2023: survey: Table 4 (Student Survey) heading not found`<br />`418 2023: overall_attendance: expected 3 numbers in 'Overall attendance rate for students at this school 92%', got 1` |
| school_context_block | 12 | `2055 2023: school_context: coeducational line not found`<br />`2055 2023: school_context: Independent Public School line not found`<br />`2055 2023: school_context: year levels offered line not found` |
| contact_block | 4 | `2055 2023: contact: section heading not found`<br />`5727 2023: contact: section heading not found`<br />`2055 2024: contact: section heading not found` |
| parent_survey_table | 2 | `2055 2023: survey: Table 3 (Parent/Caregiver Survey) heading not found`<br />`2055 2024: survey: Table 3 (Parent/Caregiver Survey) heading not found` |
| staff_survey_table | 2 | `2055 2023: survey: Table 5 (Staff Survey) heading not found`<br />`2055 2024: survey: Table 5 (Staff Survey) heading not found` |
| enrolments_table | 2 | `1755 2023: enrolments: Table 1 year-header row not found on any page`<br />`1271 2025: enrolments: Table 1 year-header row not found on any page` |
| workforce_table | 1 | `5727 2023: workforce: Table 7 year-header row not found on any page` |

## Legitimate empty states

These sections can appear with `[]` and no `parse_issues`. The parser detects the standard template placeholder text and emits an empty list rather than an error.

- `class_sizes` — `"Class size data is not available for this school."` (special schools, some P-12s).
- `parent_survey` / `student_survey` / `staff_survey` — `"Survey data is not available for this school."` (tiny schools, special schools).
- `enrolments`, `sda`, `overall_attendance`, `attendance_by_year_level` — the same sentence for each (schools with no students, or whose students are enrolled elsewhere).
- Any cell can be `null` where the report has no column for that year, because the school had no students then.
- Any survey cell can be `null` where the PDF shows `DW` (data withheld — small cohort).
- Enrolment / workforce / year-level attendance cells can be `null` where the PDF leaves the cell visually blank (small-school privacy / zero counts).
- `workforce.indigenous` values can be the string `"<5"` when the Department suppresses counts under 5.
