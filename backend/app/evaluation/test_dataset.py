
def build_dataset(language_code, prefix, sentences):
    return [
        {
            "id": f"{prefix}_{i:03d}",
            "text": text,
            "language_code": language_code,
            "category": category,
            "difficulty": difficulty,
        }
        for i, (text, category, difficulty) in enumerate(sentences, start=1)
    ]


HINDI_TEST_DATASET = build_dataset("hi-IN", "hi", [
    ("नमस्ते, वाणीबेंच एआई में आपका स्वागत है।", "greeting", "easy"),
    ("आज मौसम बहुत अच्छा है और आसमान साफ है।", "daily_conversation", "easy"),
    ("कृत्रिम बुद्धिमत्ता भारत में तेजी से विकसित हो रही है।", "technology", "medium"),
    ("क्या आप मुझे बता सकते हैं कि निकटतम रेलवे स्टेशन कहाँ है?", "question", "medium"),
    ("भारतीय भाषाओं में उच्चारण, लय और स्पष्टता का मूल्यांकन करना महत्वपूर्ण है।", "complex_sentence", "hard"),
    ("विकास, व्यवस्था और विश्लेषण जैसे शब्दों का सही उच्चारण आवश्यक है।", "pronunciation_challenge", "hard"),
    ("आपका दिन कैसा रहा?", "daily_conversation", "easy"),
    ("मुझे एक कप गर्म चाय चाहिए।", "daily_conversation", "easy"),
    ("कृपया दरवाजा बंद कर दीजिए।", "instruction", "easy"),
    ("आज सोमवार है और मुझे कार्यालय जाना है।", "daily_conversation", "easy"),
    ("मेरा नाम राहुल है और मैं दिल्ली में रहता हूँ।", "introduction", "easy"),
    ("आपसे मिलकर बहुत खुशी हुई।", "greeting", "easy"),
    ("क्या आप मेरी मदद कर सकते हैं?", "question", "easy"),
    ("यह पुस्तक बहुत रोचक और ज्ञानवर्धक है।", "daily_conversation", "medium"),
    ("भारत की संस्कृति अनेक भाषाओं और परंपराओं से समृद्ध है।", "culture", "medium"),
    ("हमें अपने पर्यावरण की रक्षा करनी चाहिए।", "environment", "medium"),
    ("तकनीकी विकास ने हमारे जीवन को काफी आसान बना दिया है।", "technology", "medium"),
    ("कृपया अपना मोबाइल फोन शांत अवस्था में रखें।", "instruction", "medium"),
    ("रेलवे स्टेशन से हवाई अड्डे तक पहुँचने में कितना समय लगेगा?", "question", "medium"),
    ("क्या इस क्षेत्र में कोई अच्छा अस्पताल उपलब्ध है?", "question", "medium"),
    ("संगीत सुनने से मन को शांति और आनंद मिलता है।", "daily_conversation", "medium"),
    ("स्वस्थ जीवन के लिए नियमित व्यायाम करना जरूरी है।", "health", "medium"),
    ("कंप्यूटर विज्ञान में एल्गोरिदम और डेटा संरचनाओं का विशेष महत्व है।", "technology", "hard"),
    ("संचार की प्रभावशीलता स्पष्टता, गति और उचित शब्द चयन पर निर्भर करती है।", "complex_sentence", "hard"),
    ("क्षमता, कृतज्ञता और स्वतंत्रता जैसे शब्दों का उच्चारण ध्यान से करें।", "pronunciation_challenge", "hard"),
    ("विश्वविद्यालय में विद्यार्थियों के लिए एक नई शोध प्रयोगशाला खोली गई है।", "education", "medium"),
    ("कृपया मुझे इस समस्या का समाधान विस्तार से समझाइए।", "instruction", "medium"),
    ("अंतरराष्ट्रीय व्यापार में पारदर्शिता और विश्वसनीयता अत्यंत आवश्यक हैं।", "business", "hard"),
    ("बारिश होने के कारण सड़क पर यातायात धीमा हो गया है।", "daily_conversation", "medium"),
    ("क्या आप जानते हैं कि यह ट्रेन किस प्लेटफॉर्म पर आएगी?", "question", "medium"),
    ("डिजिटल भुगतान प्रणाली ने खरीदारी की प्रक्रिया को सरल बनाया है।", "technology", "medium"),
    ("किसी भी भाषा की सुंदरता उसके सही उच्चारण और स्वाभाविक लय में होती है।", "complex_sentence", "hard"),
    ("प्रौद्योगिकी, प्रशासनिक व्यवस्था और विश्लेषणात्मक क्षमता महत्वपूर्ण हैं।", "pronunciation_challenge", "hard"),
    ("मुझे भारतीय इतिहास और प्राचीन वास्तुकला में रुचि है।", "culture", "medium"),
    ("कृपया निर्धारित समय से दस मिनट पहले पहुँचें।", "instruction", "easy"),
    ("हमारे शहर में सार्वजनिक परिवहन की सुविधाएँ बेहतर हो रही हैं।", "daily_conversation", "medium"),
    ("क्या ऑनलाइन आवेदन जमा करने की अंतिम तारीख कल है?", "question", "medium"),
    ("जलवायु परिवर्तन पूरी दुनिया के लिए एक गंभीर चुनौती बन गया है।", "environment", "hard"),
    ("शिक्षा प्रत्येक व्यक्ति को आत्मनिर्भर बनने का अवसर प्रदान करती है।", "education", "medium"),
    ("कृत्रिम बुद्धिमत्ता के उपयोग में नैतिक जिम्मेदारी भी महत्वपूर्ण है।", "technology", "hard"),
    ("कृपया इस दस्तावेज़ को ध्यानपूर्वक पढ़कर अपनी प्रतिक्रिया दें।", "instruction", "medium"),
    ("मेहनत, धैर्य और निरंतर अभ्यास से सफलता प्राप्त की जा सकती है।", "motivation", "medium"),
    ("व्यावसायिक निर्णय लेते समय जोखिम और संभावनाओं का विश्लेषण करना चाहिए।", "business", "hard"),
    ("क्या आप मुझे निकटतम बस स्टॉप का रास्ता बता सकते हैं?", "question", "medium"),
    ("स्वच्छ पेयजल और पौष्टिक भोजन अच्छे स्वास्थ्य के लिए जरूरी हैं।", "health", "medium"),
    ("उच्चारण परीक्षण में ध्वनियों की शुद्धता और वाक्य की स्वाभाविकता देखी जाती है।", "complex_sentence", "hard"),
    ("क्षेत्रीय भाषाओं के संरक्षण से हमारी सांस्कृतिक विविधता मजबूत होती है।", "culture", "hard"),
    ("सॉफ्टवेयर का प्रदर्शन उसकी संरचना, गुणवत्ता और परीक्षण पर निर्भर करता है।", "technology", "hard"),
    ("कृपया अगले सप्ताह होने वाली बैठक का विवरण सभी सदस्यों को भेज दें।", "instruction", "medium"),
    ("अनुसंधान और नवाचार किसी भी विकसित समाज की प्रगति के आधार हैं।", "education", "hard"),
])


ENGLISH_TEST_DATASET = build_dataset("en-IN", "en", [
    ("Hello, welcome to VaaniBench AI.", "greeting", "easy"),
    ("The weather is pleasant and the sky is clear today.", "daily_conversation", "easy"),
    ("Artificial intelligence is growing rapidly in India.", "technology", "medium"),
    ("Could you tell me where the nearest railway station is?", "question", "medium"),
    ("Accurate pronunciation, rhythm, and clarity are essential for speech evaluation.", "complex_sentence", "hard"),
    ("The development of reliable speech technology requires careful analysis.", "pronunciation_challenge", "hard"),
    ("How are you doing today?", "daily_conversation", "easy"),
    ("I would like a cup of coffee, please.", "daily_conversation", "easy"),
    ("Please close the window before you leave.", "instruction", "easy"),
    ("My name is Alex, and I live in Mumbai.", "introduction", "easy"),
    ("It is a pleasure to meet you.", "greeting", "easy"),
    ("Could you help me with this task?", "question", "easy"),
    ("The train will arrive in ten minutes.", "daily_conversation", "easy"),
    ("I enjoy reading books in my free time.", "daily_conversation", "easy"),
    ("Education plays an important role in personal development.", "education", "medium"),
    ("Renewable energy can reduce environmental pollution.", "environment", "medium"),
    ("The new software update improves system performance.", "technology", "medium"),
    ("Please keep your mobile phone on silent mode.", "instruction", "medium"),
    ("How long does it take to reach the airport from here?", "question", "medium"),
    ("Is there a pharmacy near this shopping center?", "question", "medium"),
    ("Regular exercise helps maintain a healthy lifestyle.", "health", "medium"),
    ("India is known for its diverse cultures and languages.", "culture", "medium"),
    ("The company plans to launch a new product next month.", "business", "medium"),
    ("Clear communication helps teams solve problems efficiently.", "business", "medium"),
    ("The laboratory is conducting research on multilingual speech recognition.", "technology", "hard"),
    ("Reliable communication systems are essential during emergency situations.", "complex_sentence", "hard"),
    ("The university offers scholarships to students from different backgrounds.", "education", "medium"),
    ("Please review the document carefully before submitting your application.", "instruction", "medium"),
    ("Climate change has become a major concern across the world.", "environment", "medium"),
    ("Can you explain how this machine works?", "question", "easy"),
    ("The application processes audio recordings and generates written transcripts.", "technology", "medium"),
    ("Pronunciation accuracy depends on articulation, stress, and intonation.", "pronunciation_challenge", "hard"),
    ("Entrepreneurship requires creativity, patience, and financial discipline.", "pronunciation_challenge", "hard"),
    ("The organization introduced a transparent system for evaluating performance.", "business", "hard"),
    ("We should protect natural resources for future generations.", "environment", "medium"),
    ("Please arrive at the conference venue fifteen minutes early.", "instruction", "medium"),
    ("The restaurant serves traditional dishes from different regions of India.", "culture", "medium"),
    ("What documents are required to open a bank account?", "question", "medium"),
    ("A well-designed algorithm can significantly reduce computational complexity.", "technology", "hard"),
    ("The research findings will be published in an international scientific journal.", "education", "hard"),
    ("Consistent practice improves fluency, confidence, and speaking ability.", "motivation", "medium"),
    ("The customer requested a detailed explanation of the billing process.", "business", "medium"),
    ("Modern transportation systems connect cities and rural communities.", "daily_conversation", "medium"),
    ("The microphone captures subtle variations in speech and background noise.", "technology", "hard"),
    ("Could you please repeat the last sentence more slowly?", "question", "medium"),
    ("The success of a project depends on planning, collaboration, and execution.", "complex_sentence", "hard"),
    ("Multilingual applications must handle regional accents and linguistic variations.", "complex_sentence", "hard"),
    ("The speaker demonstrated remarkable clarity throughout the presentation.", "pronunciation_challenge", "hard"),
    ("Scientific innovation can create opportunities for sustainable development.", "education", "hard"),
    ("Please send the updated schedule to all participants before Friday.", "instruction", "medium"),
])


TAMIL_TEST_DATASET = build_dataset("ta-IN", "ta", [
    ("நாளைய நிகழ்ச்சிக்கான அனைத்து ஏற்பாடுகளும் முடிக்கப்பட்டுள்ளன.", "daily_conversation", "medium"),
    ("வணக்கம், வாணிபெஞ்ச் ஏஐக்கு உங்களை வரவேற்கிறோம்.", "greeting", "easy"),
    ("இன்று வானிலை மிகவும் நன்றாக இருக்கிறது.", "daily_conversation", "easy"),
    ("இந்தியாவில் செயற்கை நுண்ணறிவு வேகமாக வளர்ந்து வருகிறது.", "technology", "medium"),
    ("அருகிலுள்ள ரயில் நிலையம் எங்கே இருக்கிறது என்று சொல்ல முடியுமா?", "question", "medium"),
    ("பேச்சின் உச்சரிப்பு, தெளிவு மற்றும் இயல்பான ஓசை மதிப்பிடப்பட வேண்டும்.", "complex_sentence", "hard"),
    ("மொழித் தொழில்நுட்பத்தின் வளர்ச்சிக்கு துல்லியமான தரவுகள் அவசியம்.", "pronunciation_challenge", "hard"),
    ("நீங்கள் எப்படி இருக்கிறீர்கள்?", "daily_conversation", "easy"),
    ("எனக்கு ஒரு கப் தேநீர் வேண்டும்.", "daily_conversation", "easy"),
    ("தயவுசெய்து கதவை மூடுங்கள்.", "instruction", "easy"),
    ("என் பெயர் அருண், நான் சென்னையில் வசிக்கிறேன்.", "introduction", "easy"),
    ("உங்களைச் சந்தித்ததில் மகிழ்ச்சி.", "greeting", "easy"),
    ("நீங்கள் எனக்கு உதவி செய்ய முடியுமா?", "question", "easy"),
    ("இந்தப் புத்தகம் மிகவும் சுவாரஸ்யமாக உள்ளது.", "daily_conversation", "easy"),
    ("நான் தினமும் காலையில் நடைப்பயிற்சி செய்கிறேன்.", "health", "easy"),
    ("கல்வி மனிதர்களின் வாழ்க்கையை மேம்படுத்துகிறது.", "education", "medium"),
    ("மரங்களை வளர்ப்பது சுற்றுச்சூழலைப் பாதுகாக்க உதவுகிறது.", "environment", "medium"),
    ("கணினி அறிவியல் பல புதிய வாய்ப்புகளை உருவாக்குகிறது.", "technology", "medium"),
    ("உங்கள் கைப்பேசியை அமைதியான நிலையில் வைக்கவும்.", "instruction", "medium"),
    ("இங்கிருந்து விமான நிலையத்திற்குச் செல்ல எவ்வளவு நேரம் ஆகும்?", "question", "medium"),
    ("இந்தப் பகுதியில் நல்ல மருத்துவமனை ஏதாவது உள்ளதா?", "question", "medium"),
    ("சத்தான உணவு உடல்நலத்திற்கு மிகவும் முக்கியமானது.", "health", "medium"),
    ("தமிழ் மொழிக்கு நீண்ட இலக்கிய வரலாறு உள்ளது.", "culture", "medium"),
    ("நிறுவனம் அடுத்த மாதம் புதிய சேவையை அறிமுகப்படுத்த உள்ளது.", "business", "medium"),
    ("தெளிவான தொடர்பு குழுவின் செயல்திறனை அதிகரிக்கிறது.", "business", "medium"),
    ("பல மொழிகளில் இயங்கும் பேச்சு அங்கீகார அமைப்பை உருவாக்குவது சவாலான பணியாகும்.", "technology", "hard"),
    ("அவசர காலங்களில் நம்பகமான தகவல் தொடர்பு அமைப்புகள் மிகவும் அவசியம்.", "complex_sentence", "hard"),
    ("பல்கலைக்கழகம் மாணவர்களுக்கு புதிய ஆராய்ச்சி வாய்ப்புகளை வழங்குகிறது.", "education", "medium"),
    ("விண்ணப்பத்தைச் சமர்ப்பிப்பதற்கு முன் அனைத்து விவரங்களையும் சரிபார்க்கவும்.", "instruction", "medium"),
    ("காலநிலை மாற்றம் உலகம் முழுவதும் கவலையை ஏற்படுத்துகிறது.", "environment", "medium"),
    ("இந்த இயந்திரம் எவ்வாறு செயல்படுகிறது என்பதை விளக்க முடியுமா?", "question", "easy"),
    ("இந்த மென்பொருள் ஒலிப்பதிவுகளை உரையாக மாற்றுகிறது.", "technology", "medium"),
    ("சரியான உச்சரிப்பிற்கு ஒலியமைப்பு மற்றும் சொற்களின் அழுத்தம் முக்கியம்.", "pronunciation_challenge", "hard"),
    ("தொழில்முனைவோருக்கு படைப்பாற்றலும் பொறுமையும் அவசியம்.", "business", "medium"),
    ("எதிர்கால தலைமுறைக்காக இயற்கை வளங்களைப் பாதுகாக்க வேண்டும்.", "environment", "medium"),
    ("கூட்டம் தொடங்குவதற்கு முன் பதினைந்து நிமிடங்கள் முன்னதாக வரவும்.", "instruction", "medium"),
    ("இந்த உணவகம் பல்வேறு பகுதிகளின் பாரம்பரிய உணவுகளை வழங்குகிறது.", "culture", "medium"),
    ("வங்கிக் கணக்கைத் தொடங்க என்ன ஆவணங்கள் தேவை?", "question", "medium"),
    ("திறமையான கணினி நிரல் செயலாக்க நேரத்தைக் குறைக்க உதவுகிறது.", "technology", "hard"),
    ("ஆராய்ச்சியின் முடிவுகள் சர்வதேச அறிவியல் இதழில் வெளியிடப்படும்.", "education", "hard"),
    ("தொடர்ச்சியான பயிற்சி பேச்சுத் திறனையும் நம்பிக்கையையும் மேம்படுத்துகிறது.", "motivation", "medium"),
    ("வாடிக்கையாளர் கட்டண விவரங்களை விரிவாக விளக்குமாறு கேட்டார்.", "business", "medium"),
    ("போக்குவரத்து வசதிகள் நகரங்களையும் கிராமங்களையும் இணைக்கின்றன.", "daily_conversation", "medium"),
    ("ஒலிவாங்கி பேச்சின் நுணுக்கமான மாற்றங்களையும் பின்னணி இரைச்சலையும் பதிவு செய்கிறது.", "technology", "hard"),
    ("கடைசி வாக்கியத்தை இன்னும் மெதுவாக மீண்டும் சொல்ல முடியுமா?", "question", "medium"),
    ("ஒரு திட்டத்தின் வெற்றி திட்டமிடல், ஒத்துழைப்பு மற்றும் செயல்படுத்தலைப் பொறுத்தது.", "complex_sentence", "hard"),
    ("பல மொழி பயன்பாடுகள் வட்டார வழக்குகளையும் உச்சரிப்பு வேறுபாடுகளையும் கையாள வேண்டும்.", "complex_sentence", "hard"),
    ("வழங்கப்பட்ட உரை முழுவதும் பேச்சாளரின் உச்சரிப்பு தெளிவாக இருந்தது.", "pronunciation_challenge", "hard"),
    ("அறிவியல் கண்டுபிடிப்புகள் நிலையான வளர்ச்சிக்கான புதிய வாய்ப்புகளை உருவாக்குகின்றன.", "education", "hard"),
    ("புதுப்பிக்கப்பட்ட அட்டவணையை வெள்ளிக்கிழமைக்கு முன் அனைவருக்கும் அனுப்பவும்.", "instruction", "medium"),
])


BENGALI_TEST_DATASET = build_dataset("bn-IN", "bn", [
    ("আগামীকালের অনুষ্ঠানের জন্য সমস্ত প্রস্তুতি সম্পন্ন হয়েছে।", "daily_conversation", "medium"),
    ("নমস্কার, বাণীবেঞ্চ এআই-তে আপনাকে স্বাগত জানাই।", "greeting", "easy"),
    ("আজ আবহাওয়া খুব সুন্দর এবং আকাশ পরিষ্কার।", "daily_conversation", "easy"),
    ("ভারতে কৃত্রিম বুদ্ধিমত্তা দ্রুত উন্নতি করছে।", "technology", "medium"),
    ("আপনি কি বলতে পারবেন নিকটতম রেলস্টেশন কোথায়?", "question", "medium"),
    ("কথার উচ্চারণ, ছন্দ এবং স্পষ্টতা মূল্যায়ন করা অত্যন্ত গুরুত্বপূর্ণ।", "complex_sentence", "hard"),
    ("ভাষা প্রযুক্তির উন্নতির জন্য নির্ভুল তথ্যের প্রয়োজন।", "pronunciation_challenge", "hard"),
    ("আপনি কেমন আছেন?", "daily_conversation", "easy"),
    ("আমার এক কাপ গরম চা চাই।", "daily_conversation", "easy"),
    ("দয়া করে দরজাটি বন্ধ করুন।", "instruction", "easy"),
    ("আমার নাম অরুণ এবং আমি কলকাতায় থাকি।", "introduction", "easy"),
    ("আপনার সঙ্গে দেখা হয়ে খুব ভালো লাগল।", "greeting", "easy"),
    ("আপনি কি আমাকে একটু সাহায্য করতে পারবেন?", "question", "easy"),
    ("এই বইটি পড়তে খুব ভালো লাগে।", "daily_conversation", "easy"),
    ("আমি প্রতিদিন সকালে হাঁটতে যাই।", "health", "easy"),
    ("শিক্ষা মানুষের জীবনে নতুন সম্ভাবনা তৈরি করে।", "education", "medium"),
    ("গাছ লাগানো পরিবেশ রক্ষায় সাহায্য করে।", "environment", "medium"),
    ("কম্পিউটার বিজ্ঞান অনেক নতুন সুযোগ তৈরি করেছে।", "technology", "medium"),
    ("অনুগ্রহ করে আপনার মোবাইল ফোনটি নীরব রাখুন।", "instruction", "medium"),
    ("এখান থেকে বিমানবন্দরে যেতে কত সময় লাগবে?", "question", "medium"),
    ("এই এলাকায় কি কোনো ভালো হাসপাতাল আছে?", "question", "medium"),
    ("সুস্থ থাকার জন্য পুষ্টিকর খাবার খাওয়া জরুরি।", "health", "medium"),
    ("বাংলা ভাষার একটি সমৃদ্ধ সাহিত্যিক ঐতিহ্য রয়েছে।", "culture", "medium"),
    ("কোম্পানিটি আগামী মাসে একটি নতুন পরিষেবা চালু করবে।", "business", "medium"),
    ("স্পষ্ট যোগাযোগ দলের কাজের দক্ষতা বাড়ায়।", "business", "medium"),
    ("বহুভাষিক বক্তৃতা শনাক্তকরণ ব্যবস্থা তৈরি করা একটি জটিল কাজ।", "technology", "hard"),
    ("জরুরি পরিস্থিতিতে নির্ভরযোগ্য যোগাযোগ ব্যবস্থা অত্যন্ত প্রয়োজনীয়।", "complex_sentence", "hard"),
    ("বিশ্ববিদ্যালয়টি শিক্ষার্থীদের জন্য নতুন গবেষণার সুযোগ দিচ্ছে।", "education", "medium"),
    ("আবেদন জমা দেওয়ার আগে সমস্ত তথ্য ভালোভাবে পরীক্ষা করুন।", "instruction", "medium"),
    ("জলবায়ু পরিবর্তন সারা বিশ্বের জন্য একটি বড় সমস্যা হয়ে উঠেছে।", "environment", "medium"),
    ("এই যন্ত্রটি কীভাবে কাজ করে তা কি বুঝিয়ে বলতে পারবেন?", "question", "easy"),
    ("এই সফটওয়্যার অডিও রেকর্ডিংকে লেখায় রূপান্তর করে।", "technology", "medium"),
    ("সঠিক উচ্চারণের জন্য ধ্বনি, ছন্দ এবং স্বরের ওঠানামা গুরুত্বপূর্ণ।", "pronunciation_challenge", "hard"),
    ("উদ্যোক্তা হওয়ার জন্য সৃজনশীলতা এবং ধৈর্য প্রয়োজন।", "business", "medium"),
    ("ভবিষ্যৎ প্রজন্মের জন্য প্রাকৃতিক সম্পদ রক্ষা করা উচিত।", "environment", "medium"),
    ("সভা শুরু হওয়ার পনেরো মিনিট আগে উপস্থিত থাকুন।", "instruction", "medium"),
    ("এই রেস্তোরাঁয় বিভিন্ন অঞ্চলের ঐতিহ্যবাহী খাবার পাওয়া যায়।", "culture", "medium"),
    ("ব্যাঙ্ক অ্যাকাউন্ট খুলতে কী কী নথি প্রয়োজন?", "question", "medium"),
    ("একটি উন্নত অ্যালগরিদম কম্পিউটারের কাজের সময় কমাতে পারে।", "technology", "hard"),
    ("গবেষণার ফলাফল একটি আন্তর্জাতিক বিজ্ঞান পত্রিকায় প্রকাশিত হবে।", "education", "hard"),
    ("নিয়মিত অনুশীলন কথা বলার দক্ষতা এবং আত্মবিশ্বাস বাড়ায়।", "motivation", "medium"),
    ("গ্রাহক বিলের বিস্তারিত ব্যাখ্যা চেয়েছেন।", "business", "medium"),
    ("আধুনিক পরিবহন ব্যবস্থা শহর ও গ্রামের মধ্যে যোগাযোগ সহজ করে।", "daily_conversation", "medium"),
    ("মাইক্রোফোন কথার সূক্ষ্ম পরিবর্তন এবং পেছনের শব্দ রেকর্ড করে।", "technology", "hard"),
    ("শেষ বাক্যটি কি আরেকবার একটু ধীরে বলতে পারবেন?", "question", "medium"),
    ("একটি প্রকল্পের সাফল্য পরিকল্পনা, সহযোগিতা এবং বাস্তবায়নের উপর নির্ভর করে।", "complex_sentence", "hard"),
    ("বহুভাষিক অ্যাপ্লিকেশনকে আঞ্চলিক উচ্চারণ এবং ভাষার বৈচিত্র্য বুঝতে হবে।", "complex_sentence", "hard"),
    ("পুরো উপস্থাপনা জুড়ে বক্তার উচ্চারণ অত্যন্ত স্পষ্ট ছিল।", "pronunciation_challenge", "hard"),
    ("বৈজ্ঞানিক উদ্ভাবন টেকসই উন্নয়নের নতুন সুযোগ তৈরি করতে পারে।", "education", "hard"),
    ("শুক্রবারের আগে সংশোধিত সময়সূচি সকল অংশগ্রহণকারীর কাছে পাঠিয়ে দিন।", "instruction", "medium"),
])


ALL_TEST_DATASETS = (
    HINDI_TEST_DATASET
    + ENGLISH_TEST_DATASET
    + TAMIL_TEST_DATASET
    + BENGALI_TEST_DATASET
)


if __name__ == "__main__":
    print("===== VAANIBENCH DATASET VALIDATION =====")

    datasets = {
        "Hindi": HINDI_TEST_DATASET,
        "English": ENGLISH_TEST_DATASET,
        "Tamil": TAMIL_TEST_DATASET,
        "Bengali": BENGALI_TEST_DATASET,
    }

    for language, dataset in datasets.items():
        print(f"{language}: {len(dataset)} sentences")

    ids = [item["id"] for item in ALL_TEST_DATASETS]

    print(f"\nTotal sentences: {len(ALL_TEST_DATASETS)}")
    print(f"Unique IDs: {len(set(ids))}")

    assert len(HINDI_TEST_DATASET) == 50
    assert len(ENGLISH_TEST_DATASET) == 50
    assert len(TAMIL_TEST_DATASET) == 50
    assert len(BENGALI_TEST_DATASET) == 50
    assert len(ALL_TEST_DATASETS) == 200
    assert len(ids) == len(set(ids))

    print("\nDataset validation successful!")
