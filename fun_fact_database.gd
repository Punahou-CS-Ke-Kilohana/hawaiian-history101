extends Node

const FUN_FACTS: Array[String] = [

	# ==========================================
	# HAWAIIAN HISTORY
	# ==========================================

	"Polynesian voyagers settled the Hawaiian Islands more than 1,000 years ago.",
	"Early Polynesian navigators crossed thousands of miles of open ocean without compasses or GPS.",
	"In 1778, Captain James Cook made the first recorded European contact with the Hawaiian Islands.",
	"Captain James Cook named Hawaiʻi the Sandwich Islands after the Earl of Sandwich.",
	"Captain James Cook was killed at Kealakekua Bay on Hawaiʻi Island in 1779.",
	"The Battle of Kepaniwai was fought in 1790 between forces from Maui and Hawaiʻi.",
	"The Battle of Nuʻuanu in 1795 was a major event in Kamehameha I's campaign to unite Hawaiʻi.",
	"Kamehameha I united the Hawaiian Islands in 1810.",
	"Kauaʻi joined Kamehameha's kingdom through a peaceful agreement rather than a military conquest.",
	"The Kamehameha dynasty ruled the Hawaiian Kingdom from 1795 until 1874.",
	"In 1819, Liholiho helped bring an end to the traditional kapu system.",
	"The first Christian missionaries arrived in Hawaiʻi in 1820.",
	"Lahaina served as the capital of the Hawaiian Kingdom from 1820 to 1845.",
	"Honolulu became the capital of the Hawaiian Kingdom in 1845.",
	"The Great Māhele was a major land redistribution that began under Kamehameha III in the 1840s.",
	"The first sugar plantation in Hawaiʻi opened on Kauaʻi in 1835.",
	"The Royal Hawaiian Band was established in 1836 by King Kamehameha III.",
	"Workers from China, Japan, Portugal, Korea, and the Philippines helped shape modern Hawaiʻi.",
	"David Kalākaua became king in 1874 after being elected by the Hawaiian legislature.",
	"Queen Liliʻuokalani became the last reigning monarch of the Hawaiian Kingdom in 1891.",
	"The Hawaiian Kingdom was overthrown in 1893.",
	"Queen Liliʻuokalani was placed under house arrest at ʻIolani Palace.",
	"Hawaiʻi was annexed by the United States in 1898.",
	"Hawaiʻi became a U.S. territory in 1900.",
	"Queen Liliʻuokalani passed away in 1917.",
	"Hawaiʻi became the 50th U.S. state on August 21, 1959.",

	# ==========================================
	# HAWAIIAN ROYALTY
	# ==========================================

	"King Kalākaua became the first reigning monarch known to circumnavigate the globe in 1881.",
	"ʻIolani Palace was completed in 1882 and featured modern amenities such as indoor plumbing.",
	"ʻIolani Palace received electric lighting in 1886, before the White House.",
	"ʻIolani Palace had a telephone line connecting it to the royal boathouse.",
	"Queen Liliʻuokalani composed more than 160 songs and chants.",
	"Queen Liliʻuokalani composed the famous Hawaiian song Aloha ʻOe.",
	"Aloha ʻOe was inspired by a farewell embrace witnessed by Queen Liliʻuokalani.",
	"The Hawaiian Kingdom maintained diplomatic relationships with countries around the world.",
	"The Hawaiian flag contains eight horizontal stripes representing the eight main islands.",
	"The Hawaiian flag includes the British Union Jack in its upper-left corner.",
	"King Kalākaua traveled to many countries during his historic journey around the world.",

	# ==========================================
	# NAVIGATION AND VOYAGING
	# ==========================================

	"Polynesian navigators used stars, ocean swells, winds, and clouds to navigate the Pacific.",
	"Traditional Polynesian navigators could recognize the direction of distant islands by observing seabirds.",
	"Double-hulled voyaging canoes carried Polynesian settlers across the Pacific Ocean.",
	"Early voyagers brought essential plants such as kalo, ʻulu, maiʻa, and ʻuala to Hawaiʻi.",
	"Some traditional Polynesian navigation systems use stars rising and setting along the horizon.",
	"The Hōkūleʻa voyaging canoe helped revive traditional Polynesian navigation.",
	"In 2013, Hōkūleʻa began the Mālama Honua Worldwide Voyage.",
	"The Mālama Honua Worldwide Voyage covered more than 60,000 nautical miles.",
	"The Mālama Honua Worldwide Voyage visited 27 nations before completing its journey in 2017.",
	"Traditional voyaging canoes were often lashed together using cordage made from coconut fibers.",

	# ==========================================
	# HAWAIIAN LANGUAGE AND CULTURE
	# ==========================================

	"The Hawaiian alphabet contains just 13 letters.",
	"The Hawaiian alphabet has five vowels and seven consonants, plus the ʻokina.",
	"The ʻokina represents a glottal stop in the Hawaiian language.",
	"The kahakō is a macron that indicates a lengthened vowel.",
	"Before written Hawaiian developed, knowledge was passed down through chants, stories, and oral traditions.",
	"The Hawaiian language experienced a major decline in schools after the 1896 language restriction.",
	"Hawaiian and English are both official languages of the State of Hawaiʻi.",
	"Hawaiian became an official state language under the 1978 constitutional convention.",
	"The word mālama means to care for, preserve, or protect.",
	"Aloha can express love, affection, compassion, and a greeting or farewell.",
	"Traditional Hawaiian knowledge connects people, land, ocean, and natural resources.",
	"An ahupuaʻa was a traditional land division extending from the mountains to the sea.",
	"Mauka refers to the direction toward the mountains.",
	"Makai refers to the direction toward the ocean.",
	"Ahupuaʻa systems helped communities access resources from both the mountains and the sea.",
	"Kalo, or taro, is one of the most important traditional Hawaiian food plants.",
	"Poi is made by pounding cooked kalo into a paste.",

	# ==========================================
	# HAWAIIAN GODS AND LEGENDS
	# ==========================================

	"In Hawaiian tradition, Kāne is associated with creation, freshwater, and life.",
	"Kū is associated with strength, warfare, and protection.",
	"Lono is associated with agriculture, rainfall, peace, and fertility.",
	"Kanaloa is associated with the ocean and marine life.",
	"Pele is the celebrated goddess of volcanoes and fire.",
	"According to Hawaiian tradition, Pele is associated with Halemaʻumaʻu Crater.",
	"Laka is associated with hula, forests, and the natural world.",
	"Poliʻahu is a goddess associated with snow and Mauna Kea.",
	"Maui is a legendary demigod known for his cleverness and heroic deeds.",
	"One famous legend tells how Maui used a magical fishhook to pull islands from the ocean.",
	"Hina is associated with the moon and its cycles in Hawaiian traditions.",
	"Kamapuaʻa is a legendary figure often depicted as a pig or a human-pig form.",
	"The Makahiki season honors Lono and traditionally emphasizes peace and celebration.",

	# ==========================================
	# ANCIENT HAWAIIAN GAMES AND SPORTS
	# ==========================================

	"Kōnane is a traditional Hawaiian strategy game similar to checkers.",
	"Traditional kōnane pieces were made from black lava rock and white coral.",
	"ʻUlu maika is a traditional Hawaiian game similar to bowling.",
	"Moa paheʻe involved sliding long darts between narrow stakes.",
	"ʻŌʻō ihe involved throwing spears at targets.",
	"Kūkini were trained runners who served as messengers for Hawaiian chiefs.",
	"Hukihuki is a traditional Hawaiian form of tug-of-war.",
	"Uma is a traditional Hawaiian form of hand wrestling.",
	"Mokomoko refers to traditional Hawaiian boxing.",
	"Haka moa was a traditional standing chicken-fighting contest.",
	"Heʻe hōlua was an ancient Hawaiian sport involving sledding down steep slopes.",
	"Some traditional hōlua sledding tracks were built from carefully arranged stones.",
	"Surfing is known in Hawaiian as heʻe nalu, meaning wave sliding.",
	"Surfing was practiced by people of different social classes in ancient Hawaiʻi.",
	"Some Hawaiian royal surfboards, called olo, were exceptionally long and heavy.",

	# ==========================================
	# HAWAIIAN MUSIC AND INVENTIONS
	# ==========================================

	"The ʻukulele was adapted in Hawaiʻi from small Portuguese string instruments.",
	"Portuguese immigrants from Madeira brought instruments that helped inspire the ʻukulele.",
	"The word ʻukulele is commonly translated as jumping flea.",
	"Joseph Kekuku from Lāʻie is credited with developing the modern steel guitar.",
	"The steel guitar became influential in American country and Hawaiian music.",
	"King Kamehameha III established the King's Band, which eventually became the Royal Hawaiian Band.",
	"Don Ho became internationally famous for his song Tiny Bubbles.",
	"The first newspaper printed west of the Rocky Mountains was published in Hawaiian.",
	"Ka Lama Hawaiʻi was first published in 1834 at Lahainaluna Seminary.",
	"Traditional Hawaiian bamboo nose flutes are called ʻohe hano ihu.",

	# ==========================================
	# NATURE AND GEOGRAPHY
	# ==========================================

	"The Island of Hawaiʻi is the youngest major island in the Hawaiian chain.",
	"The Island of Hawaiʻi is still growing due to volcanic activity.",
	"Kīlauea is one of the world's most active volcanoes.",
	"Volcanic activity from Kīlauea created new coastal land near Kalapana.",
	"Astronauts trained on Hawaiian volcanic landscapes because they resembled parts of the lunar surface.",
	"The Hawaiian Islands are home to many unique plants and animals found nowhere else.",
	"The Hawaiian hoary bat, or ʻōpeʻapeʻa, is native to Hawaiʻi.",
	"Before humans arrived, Hawaiʻi had very few native land mammals.",
	"The Hawaiian Islands are located in the middle of the Pacific Ocean.",
	"Mauna Kea is the tallest mountain in Hawaiʻi when measured from its underwater base.",
	"Kahoʻolawe is the smallest of the eight main Hawaiian Islands.",
	"Kahoʻolawe was used as a military training and bombing area during the 20th century.",
	"Access to parts of Kahoʻolawe remains restricted because of unexploded ordnance.",
	"Niʻihau is privately owned and is often called the Forbidden Isle.",
	"Niʻihau is known for efforts to preserve the Hawaiian language and traditional culture.",
	"ʻŌhiʻa lehua trees are among the most important native Hawaiian forest trees.",
	"ʻUlu, or breadfruit, was an important traditional food crop in Hawaiʻi.",
	"Ancient Hawaiian farmers cultivated kalo in irrigated terraces called loʻi.",
	"Limu is the Hawaiian word for seaweed.",
	"Ancient Hawaiians harvested many varieties of limu for food.",
	"Butterflies and other insects are important pollinators in Hawaiian ecosystems.",

	# ==========================================
	# TRADITIONAL HAWAIIAN LIFE
	# ==========================================

	"Traditional Hawaiian farmers used stone-lined channels called ʻauwai to direct water.",
	"Kukui nuts were traditionally used as a source of light.",
	"Kukui is also known as the candlenut tree.",
	"Kapa is traditional Hawaiian cloth made from beaten plant bark.",
	"Traditional kapa makers used carved wooden beaters called iʻe kuku.",
	"Ancient Hawaiians used volcanic rock and coral in traditional games.",
	"Petroglyphs, called kiʻi pōhaku, can be found carved into Hawaiian lava fields.",
	"Some Hawaiian petroglyphs depict people, animals, and important events.",
	"Traditional Hawaiian fishponds helped communities manage and harvest fish.",
	"Traditional Hawaiian homes often consisted of several separate thatched structures.",
	"Traditional Hawaiian lunar calendars helped guide fishing and farming activities.",
	"Ancient Hawaiians used gourds called ipu for containers and musical instruments.",
	"Native Hawaiian canoe builders used coconut fiber cordage to secure canoe components.",
	"Some traditional Hawaiian tools were made using volcanic glass and shark teeth.",
	"Traditional Hawaiian featherworkers created elaborate cloaks and helmets for royalty.",
	"Red and yellow feathers were especially valued in traditional Hawaiian featherwork.",

	# ==========================================
	# MODERN HAWAII
	# ==========================================

	"The first hotel in Waikīkī, the Moana Hotel, opened in 1901.",
	"The Moana Hotel is often called the First Lady of Waikīkī.",
	"Duke Kahanamoku won five Olympic medals as a swimmer.",
	"Duke Kahanamoku helped introduce surfing to audiences around the world.",
	"Duke Kahanamoku used his surfboard to help rescue fishermen in California in 1925.",
	"During World War II, special currency marked HAWAII was issued for use in the islands.",
	"The attack on Pearl Harbor took place on December 7, 1941.",
	"The USS Missouri is now part of the Pearl Harbor historic sites.",
	"Japan signed its surrender aboard the USS Missouri in Tokyo Bay in 1945.",
	"Barack Obama, the 44th President of the United States, was born in Honolulu.",
	"Hawaiʻi hosted the Asia-Pacific Economic Cooperation summit in 2011.",
	"The NFL Pro Bowl was hosted in Hawaiʻi for many years.",
	"Hawaiʻi is the only U.S. state made entirely of islands.",
	"Hawaiʻi is the only U.S. state with a royal palace.",

]
static func get_random_fact() -> String:
	return FUN_FACTS[randi_range(0, FUN_FACTS.size() - 1)]
