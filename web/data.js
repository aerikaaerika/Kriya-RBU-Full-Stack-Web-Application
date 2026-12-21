const SOURCES={
 fee:['Published fee schedule 2026–27','https://rbuchd.in/documents/Fee-Structure-2026-27.pdf'],
 admission:['RBU admissions information','https://admissions.rbuchd.in/'],
 contact:['University contact page','https://rbuchd.in/contact-us/'],
 hostel:['Official hostel charges','https://rbuchd.in/hostel-fee/'],
 life:['RBU fresher information','https://freshers.rbuchd.in/'],
 campus:['Campus life','https://rbuchd.in/campus-life/']
};
const PROGRAMMES=[
 {name:'BCA',aliases:['bca','bachelor of computer applications','बीसीए'],area:'Computing',level:'UG',years:3,fee:95000,sem:47500},
 {name:'BCA (AI)',aliases:['bca ai','bca artificial intelligence','bca with ai'],area:'Computing',level:'UG',years:3,fee:105000,sem:52500},
 {name:'BCA (Data Science)',aliases:['bca data science'],area:'Computing',level:'UG',years:3,fee:105000,sem:52500},
 {name:'BCA (Cyber Security)',aliases:['bca cyber security','bca cybersecurity'],area:'Computing',level:'UG',years:3,fee:105000,sem:52500},
 {name:'BCA (Full Stack)',aliases:['bca full stack'],area:'Computing',level:'UG',years:3,fee:105000,sem:52500},
 {name:'MCA',aliases:['mca','master of computer applications','एमसीए'],area:'Computing',level:'PG',years:2,fee:115000,sem:57500},
 {name:'MCA (AI & ML)',aliases:['mca ai ml','mca ai','mca artificial intelligence'],area:'Computing',level:'PG',years:2,fee:115000,sem:57500},
 {name:'B.Sc (IT)',aliases:['bsc it','b sc it','bsc information technology'],area:'Computing',level:'UG',years:3,fee:85000,sem:42500},
 {name:'B.Tech CSE',aliases:['btech cse','b tech cse','btech','b tech','बीटेक','computer science engineering'],area:'Engineering',level:'UG',years:4,fee:160000,sem:80000},
 {name:'B.Tech (AI & ML)',aliases:['btech ai ml','b tech ai ml','btech ai','b tech ai'],area:'Engineering',level:'UG',years:4,fee:170000,sem:85000},
 {name:'B.Tech Civil Engineering',aliases:['btech civil','b tech civil engineering','civil engineering','btech ce'],area:'Engineering',level:'UG',years:4,fee:110000,sem:55000},
 {name:'B.Tech Mechanical Engineering',aliases:['btech mechanical','b tech mechanical engineering','mechanical engineering','btech me'],area:'Engineering',level:'UG',years:4,fee:110000,sem:55000},
 {name:'BBA (Sunstone)',aliases:['bba sunstone','bba','बीबीए'],area:'Management',level:'UG',years:3,fee:100000,sem:50000},
 {name:'BBA (Business Analytics)',aliases:['bba business analytics','bba analytics'],area:'Management',level:'UG',years:3,fee:130000,sem:65000},
 {name:'MBA (Sunstone)',aliases:['mba sunstone','mba','एमबीए'],area:'Management',level:'PG',years:2,fee:162500,sem:81250},
 {name:'MBA (Business & Data Analytics)',aliases:['mba business data analytics','mba data analytics','mba business analytics'],area:'Management',level:'PG',years:2,fee:190000,sem:95000}
];
const TOPICS=[['▤','Courses & programmes','What courses are available?'],['₹','Fee structure','What is the BCA fee?'],['✓','Eligibility','What is BCA eligibility?'],['▣','Admission process','How do I apply for admission?'],['◇','Scholarships','What scholarships are available?'],['⌂','Campus & hostel','What is the hostel fee?'],['▥','Placements','Tell me about placements'],['☎','Contact admissions','How can I contact admissions?']];
const INTENTS={
fee:['fees','fee','cost','tuition','semester fee','annual fee','price','kharcha','fees kitni','fees kya hai','फीस','शुल्क','खर्च','पैसे','fess','feees'],
eligibility:['eligibility','eligible','qualification','requirements','marks','percentage','criteria','admission criteria','kitne marks','yogyata','योग्यता','पात्रता','अंक'],
duration:['duration','how long','years','kitne saal','kitne year','कितने साल','अवधि'],
compare:['compare','difference','versus','vs','which is better','farak','difference kya','अंतर','तुलना'],
courses:['course','courses','programmes','programs','degrees','study options','available courses','कोर्स','पाठ्यक्रम'],
apply:['admission','application','apply','admission process','registration','admission kaise','kaise apply','दाखिला','प्रवेश','आवेदन'],
document:['document','documents','certificate','marksheet','paperwork','दस्तावेज','प्रमाणपत्र'],
scholarship:['scholarship','scholarships','scholership','financial aid','merit','concession','छात्रवृत्ति','स्कॉलरशिप'],
hostel:['hostel','hostels','mess','ac room','room','accommodation','हॉस्टल','छात्रावास','hostal'],
placement:['placement','placements','placement package','recruitment','job','jobs','internship','salary','package','नौकरी','प्लेसमेंट'],
deadline:['deadline','last date','admission open','date','admissions kab','कब','अंतिम तिथि'],
contact:['contact','phone','call','counsellor','counselor','helpline','email','location','address','visit','kaha','कहाँ','संपर्क','पता','नंबर'],
campus:['campus','library','sports','facilities','campus life','कैंपस','सुविधाएं','लाइब्रेरी'],
greet:['hi','hello','hey','namaste','hlo','hii','hiii','नमस्ते','सत श्री अकाल','sat sri akal'],
thanks:['thank you','thanks','thx','shukriya','धन्यवाद','शुक्रिया']
};
