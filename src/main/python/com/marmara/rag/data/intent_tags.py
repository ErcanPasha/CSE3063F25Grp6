intent_tags_list: object = [
# --- AKADEMİK KADRO & KİŞİLER (Daha belirgin ayrımlar) ---
    "Faculty_Profile",          # "Faculty_Member" yerine. Hoca hakkında genel bilgi.
    "Instructor_Contact_Info",  # Sadece "Contact_Info" yerine. Hoca iletişim bilgisi.
    "Instructor_Office_Loc",    # "Office_Location" yerine. Hoca ofisi.
    "Academic_Biography",       # "Biography" yerine. Akademik geçmiş.
    "Research_Areas",           # "Interests" yerine "Areas" daha literatür odaklı.
    "Publication_List",         # Yayın listesi olduğu netleşti.
    "Thesis_Advisor_Info",      # Tez danışmanlığı bilgisi.
    "Teaching_Assistants",      # "Teaching_Staff" çok geneldi, asistanları ayırdık.

    # --- DERSLER & EĞİTİM (En kritik değişiklikler burada) ---
    "Course_General_Info",      # *YENİ*: Dersin hocası, kodu, amacı (Who gives X? için).
    "Course_Weekly_Plan",       # *YENİ*: "Syllabus" yerine. Haftalık konu akışı.
    "Course_Prerequisites",     # Ön koşullar.
    "Course_ECTS_Credits",      # Kredi bilgisi.
    "Mandatory_Courses",        # Zorunlu dersler listesi.
    "Technical_Electives",      # "Elective_Course" yerine teknik seçmeliler.
    "Non_Technical_Electives",  # Sosyal seçmeliler (Ayrı olması iyidir).
    "Curriculum_Structure",     # Müfredat yapısı (Hangi dönem ne var).
    "Lab_Experiments",          # "Lab_Work" yerine deney/laboratuvar içeriği.
    "Internship_Procedures",    # Staj prosedürleri.
    "Graduation_Project_Rules", # Bitirme projesi kuralları.
    "Prep_School_Exemption",    # Hazırlık muafiyeti (Daha spesifik).

    # --- SINAV & DEĞERLENDİRME ---
    "Exam_Calendar",            # "Schedule" yerine Takvim.
    "Assessment_Criteria",      # *YENİ*: "Midterm_Final" yerine. Vize/Final yüzdeleri.
    "Grading_Scale",            # "Grading_System" yerine. Harf notu skalası (AA, BB).
    "GPA_Calculation_Rules",    # GANO hesaplama kuralları.
    "Excuse_Exam_Rules",        # Mazeret sınavı kuralları.
    "Grade_Objection",          # Not itirazı.

    # --- KAYIT & İDARİ İŞLER ---
    "Course_Registration",      # *YENİ*: Ders seçimi (Dönem başı).
    "New_Student_Enrollment",   # *YENİ*: Üniversiteye ilk kayıt (YKS sonrası).
    "Tuition_Payment",          # Harç ödeme.
    "Academic_Calendar_Dates",  # Başlangıç, bitiş, tatil tarihleri.
    "Academic_Regulations",     # Genel yönetmelikler.
    "Double_Major_Rules",       # ÇAP kuralları.
    "Minor_Program_Rules",      # Yandal kuralları.
    "Lateral_Transfer_Req",     # Yatay geçiş şartları.
    "Vertical_Transfer_Req",    # Dikey geçiş şartları.
    "Course_Exemption",         # Ders saydırma/muafiyet.
    "Transcript_Request",       # Transkript alma.
    "Student_Affairs_Contact",  # Öğrenci işleri iletişim.
    "Advisor_Selection",        # Danışman atama/onay.

    # --- KAMPÜS & YAŞAM ---
    "Campus_Facilities",        # "Map" yerine tesisler (Harita + Binalar).
    "Dormitory_Accommodation",  # Yurt ve barınma.
    "Library_Resources",        # Kütüphane.
    "Dining_Services",          # "Cafeteria" yerine yemek hizmetleri.
    "Transportation_Shuttle",   # Ulaşım ve servisler.
    "Health_Medico",            # Sağlık hizmetleri.
    "Scholarship_Opportunities",# Burs imkanları.
    "Student_Clubs_Activities", # Kulüpler ve etkinlikler.
    "Exchange_Programs",        # Erasmus/Farabi vb. genel ad.
    "IT_Services_BYS",          # *YENİ*: "Software_Systems" yerine BYS/OBS kullanımı.

    # --- BÖLÜM SPESİFİK (CS) ---
    "Software_Eng_Topics",      # Yazılım müh. konuları.
    "Hardware_Architecture",    # Donanım ve mimari.
    "AI_and_Data_Science",      # Yapay zeka ve Veri (Birleştirmek mantıklı olabilir).
    "Computer_Networks",        # Ağlar.
    "Cyber_Security_Info",      # Güvenlik.
    "Robotics_Automation",      # Robotik.
    "Algorithms_Theory",        # Algoritma ve teori.

    # --- GENEL ---
    "General_Announcements",    # Duyurular.
    "Official_Forms",           # Dilekçeler ve formlar.
    "Disciplinary_Rules"        # "Ethics_Discipline" yerine disiplin kuralları.
]