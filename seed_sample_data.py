from datetime import datetime, timedelta

from backend.app import create_app
from backend.extensions import db
from backend.models import Department, Cluster, Complaint, StatusHistory
from backend.services import DEPARTMENT_NAMES


app = create_app()

NAMES = [
    "Arun Kumar", "Priya S", "Karthik R", "Divya M", "Vijay Anand",
    "Meena Devi", "Suresh B", "Anitha K", "Rahul S", "Lakshmi P",
    "Praveen Kumar", "Kavitha R", "Manoj T", "Revathi S", "Deepak M",
    "Nandhini K", "Saravanan P", "Swathi R", "Gokul V", "Harini S",
    "Ashwin Kumar", "Pavithra M", "Ramesh B", "Keerthana S", "Dinesh R",
    "Sandhya K", "Mohan P", "Janani V", "Surya M", "Aishwarya R",
    "Bala Murugan", "Shalini S", "Naveen K", "Ramya P", "Vignesh R",
    "Gayathri M", "Prakash S", "Monisha K", "Hari Kumar", "Sangeetha R",
    "Lokesh M", "Abinaya S", "Kiran P", "Dharani V", "Madhan R",
    "Nithya K", "Santhosh B", "Yamini S", "Aravind M", "Preethi R"
]

# Each entry represents one complaint group.
# The count determines how many complaints belong to that group.
GROUPS = [
    {
        "department": "Electricity",
        "issue": "Streetlight not working",
        "area": "T Nagar",
        "ward": "113",
        "pin": "600017",
        "severity": 3,
        "priority": 78,
        "status": "Pending",
        "count": 5,
        "summary": "Streetlights are not working in the locality.",
        "en": "Streetlights on our road have not been working for several days.",
        "ta": "எங்கள் தெருவில் பல நாட்களாக தெருவிளக்குகள் எரியவில்லை.",
        "hi": "हमारी सड़क की स्ट्रीट लाइट कई दिनों से काम नहीं कर रही है."
    },
    {
        "department": "Electricity",
        "issue": "Power fluctuation",
        "area": "Velachery",
        "ward": "178",
        "pin": "600042",
        "severity": 4,
        "priority": 85,
        "status": "In Progress",
        "count": 4,
        "summary": "Frequent power fluctuations reported.",
        "en": "There are frequent power fluctuations in our locality.",
        "ta": "எங்கள் பகுதியில் அடிக்கடி மின்சார ஏற்ற இறக்கம் ஏற்படுகிறது.",
        "hi": "हमारे इलाके में बार-बार बिजली का उतार-चढ़ाव हो रहा है."
    },
    {
        "department": "Water Supply",
        "issue": "Water leakage",
        "area": "Anna Nagar",
        "ward": "101",
        "pin": "600040",
        "severity": 4,
        "priority": 90,
        "status": "Pending",
        "count": 5,
        "summary": "Water pipeline leakage on the main road.",
        "en": "Water is leaking continuously from a damaged pipeline.",
        "ta": "சேதமடைந்த குழாயிலிருந்து தொடர்ந்து தண்ணீர் கசிகிறது.",
        "hi": "क्षतिग्रस्त पाइपलाइन से लगातार पानी का रिसाव हो रहा है."
    },
    {
        "department": "Water Supply",
        "issue": "Low water pressure",
        "area": "Mylapore",
        "ward": "124",
        "pin": "600004",
        "severity": 3,
        "priority": 65,
        "status": "Resolved",
        "count": 4,
        "summary": "Residents are receiving water at very low pressure.",
        "en": "Water pressure is very low in our residential area.",
        "ta": "எங்கள் குடியிருப்பு பகுதியில் தண்ணீர் அழுத்தம் மிகவும் குறைவாக உள்ளது.",
        "hi": "हमारे रिहायशी इलाके में पानी का दबाव बहुत कम है."
    },
    {
        "department": "Roads",
        "issue": "Potholes",
        "area": "Tambaram",
        "ward": "70",
        "pin": "600045",
        "severity": 5,
        "priority": 95,
        "status": "In Progress",
        "count": 5,
        "summary": "Large potholes are causing difficulty for commuters.",
        "en": "There are several dangerous potholes on our main road.",
        "ta": "எங்கள் முக்கிய சாலையில் பல ஆபத்தான பள்ளங்கள் உள்ளன.",
        "hi": "हमारी मुख्य सड़क पर कई खतरनाक गड्ढे हैं."
    },
    {
        "department": "Roads",
        "issue": "Damaged road",
        "area": "Perungudi",
        "ward": "182",
        "pin": "600096",
        "severity": 4,
        "priority": 75,
        "status": "Pending",
        "count": 4,
        "summary": "Road surface is damaged and needs repair.",
        "en": "The road surface is damaged and difficult to travel on.",
        "ta": "சாலையின் மேற்பரப்பு சேதமடைந்து பயணம் செய்ய சிரமமாக உள்ளது.",
        "hi": "सड़क की सतह खराब हो गई है और उस पर चलना मुश्किल है."
    },
    {
        "department": "Sanitation and Drainage",
        "issue": "Drainage overflow",
        "area": "Adyar",
        "ward": "175",
        "pin": "600020",
        "severity": 5,
        "priority": 98,
        "status": "Resolved",
        "count": 5,
        "summary": "Drainage water is overflowing onto the street.",
        "en": "Drainage water is overflowing onto the road and creating a bad smell.",
        "ta": "கழிவுநீர் சாலையில் வழிந்து துர்நாற்றம் வீசுகிறது.",
        "hi": "नाली का पानी सड़क पर बह रहा है और बदबू आ रही है."
    },
    {
        "department": "Sanitation and Drainage",
        "issue": "Blocked drain",
        "area": "Kodambakkam",
        "ward": "131",
        "pin": "600024",
        "severity": 4,
        "priority": 80,
        "status": "Pending",
        "count": 4,
        "summary": "Blocked drainage is preventing proper water flow.",
        "en": "The drainage system is blocked and water is not flowing.",
        "ta": "வடிகால் அடைத்துள்ளதால் தண்ணீர் செல்லவில்லை.",
        "hi": "नाली जाम हो गई है और पानी का बहाव रुक गया है."
    },
    {
        "department": "Garbage Collection",
        "issue": "Garbage not collected",
        "area": "Porur",
        "ward": "151",
        "pin": "600116",
        "severity": 3,
        "priority": 70,
        "status": "Pending",
        "count": 4,
        "summary": "Garbage has not been collected regularly.",
        "en": "Garbage has been lying near our street for several days.",
        "ta": "எங்கள் தெருவில் பல நாட்களாக குப்பைகள் அகற்றப்படவில்லை.",
        "hi": "हमारी गली में कई दिनों से कचरा नहीं उठाया गया है."
    },
    {
        "department": "Garbage Collection",
        "issue": "Illegal waste dumping",
        "area": "Chromepet",
        "ward": "43",
        "pin": "600044",
        "severity": 4,
        "priority": 82,
        "status": "In Progress",
        "count": 3,
        "summary": "Waste is being dumped in an unauthorized location.",
        "en": "People are dumping garbage in an unauthorized open area.",
        "ta": "அனுமதியற்ற திறந்தவெளியில் மக்கள் குப்பைகளை கொட்டுகின்றனர்.",
        "hi": "लोग अनधिकृत खुले स्थान पर कचरा फेंक रहे हैं."
    },
    {
        "department": "Public Health",
        "issue": "Mosquito breeding",
        "area": "Royapuram",
        "ward": "52",
        "pin": "600013",
        "severity": 5,
        "priority": 92,
        "status": "Pending",
        "count": 3,
        "summary": "Stagnant water is creating mosquito breeding areas.",
        "en": "Stagnant water near our houses is causing mosquito problems.",
        "ta": "எங்கள் வீடுகளுக்கு அருகில் தேங்கியுள்ள நீரால் கொசுக்கள் அதிகரிக்கின்றன.",
        "hi": "हमारे घरों के पास जमा पानी से मच्छर बढ़ रहे हैं."
    },
    {
        "department": "Public Health",
        "issue": "Stray animal concern",
        "area": "Triplicane",
        "ward": "114",
        "pin": "600005",
        "severity": 3,
        "priority": 60,
        "status": "Resolved",
        "count": 4,
        "summary": "Residents have reported a stray animal safety concern.",
        "en": "Stray animals are creating safety concerns for residents.",
        "ta": "தெருவில் சுற்றித் திரியும் விலங்குகளால் குடியிருப்பாளர்களுக்கு பாதுகாப்பு பிரச்சினை உள்ளது.",
        "hi": "आवारा जानवरों के कारण निवासियों को सुरक्षा संबंधी चिंता है."
    }
]


def seed_sample_data():
    with app.app_context():

        db.create_all()

        existing = Complaint.query.filter(
            Complaint.public_id.like("JSC-DEMO-%")
        ).count()

        if existing:
            print(f"Sample data already exists: {existing} complaints.")
            print("No new records were inserted.")
            return

        for name in DEPARTMENT_NAMES:
            if not Department.query.filter_by(name=name).first():
                db.session.add(Department(name=name))

        db.session.flush()

        departments = {
            department.name: department
            for department in Department.query.all()
        }

        citizen_index = 0
        complaint_number = 1

        languages = ["English", "Tamil", "Hindi"]

        for group in GROUPS:

            department = departments[group["department"]]

            cluster = Cluster(
                department_id=department.id,
                issue_type=group["issue"],
                area=group["area"],
                summary=group["summary"],
                severity=group["severity"],
                priority_score=group["priority"],
                status=group["status"]
            )

            db.session.add(cluster)
            db.session.flush()

            for i in range(group["count"]):

                language = languages[citizen_index % 3]

                original_text = {
                    "English": group["en"],
                    "Tamil": group["ta"],
                    "Hindi": group["hi"]
                }[language]

                needs_review = complaint_number % 7 == 0

                complaint = Complaint(
                    public_id=f"JSC-DEMO-{complaint_number:03d}",
                    resident_name=NAMES[citizen_index],
                    phone=f"98765{43210 + citizen_index:05d}",
                    original_text=original_text,
                    english_text=group["en"],
                    language=language,
                    department_id=department.id,
                    issue_type=group["issue"],
                    severity=group["severity"],
                    summary=group["summary"],
                    area=group["area"],
                    pincode=group["pin"],
                    ward_number=group["ward"],
                    needs_review=needs_review,
                    status=group["status"],
                    cluster_id=cluster.id,
                    created_at=datetime.utcnow() - timedelta(days=i)
                )

                db.session.add(complaint)

                citizen_index += 1
                complaint_number += 1

            if group["status"] != "Pending":
                history = StatusHistory(
                    cluster_id=cluster.id,
                    old_status="Pending",
                    new_status=group["status"],
                    note="Sample data: status updated for testing."
                )
                db.session.add(history)

        db.session.commit()

        print("SUCCESS! 50 sample complaints inserted.")
        print("12 complaint groups created.")
        print("All 6 departments included.")
        print("You can now test the municipality portal.")


if __name__ == "__main__":
    seed_sample_data()
