from sqlalchemy import create_engine, text
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
import json
import config as cfg

engine = create_engine(cfg.DATABASE_URL, echo=False, pool_pre_ping=True)

def init_db():
    with engine.begin() as conn:
        conn.execute(text("""
        CREATE TABLE IF NOT EXISTS users (
            id INT AUTO_INCREMENT PRIMARY KEY,
            name VARCHAR(255),
            email VARCHAR(255) UNIQUE,
            username VARCHAR(255) UNIQUE,
            password_hash TEXT,
            role ENUM('patient','doctor'),
            created_at DATETIME
        ) ENGINE=InnoDB;
        """))

        conn.execute(text("""
        CREATE TABLE IF NOT EXISTS medical_records (
            id INT AUTO_INCREMENT PRIMARY KEY,
            patient_id INT,
            description TEXT,
            files_json TEXT,
            ai_output TEXT,
            created_at DATETIME,
            FOREIGN KEY (patient_id) REFERENCES users(id) ON DELETE CASCADE
        ) ENGINE=InnoDB;
        """))

        conn.execute(text("""
        CREATE TABLE IF NOT EXISTS prescriptions (
            id INT AUTO_INCREMENT PRIMARY KEY,
            patient_id INT,
            doctor_id INT,
            prescription_text TEXT,
            created_at DATETIME,
            FOREIGN KEY (patient_id) REFERENCES users(id) ON DELETE CASCADE,
            FOREIGN KEY (doctor_id) REFERENCES users(id) ON DELETE SET NULL
        ) ENGINE=InnoDB;
        """))

        conn.execute(text("""
        CREATE TABLE IF NOT EXISTS password_resets (
            id INT AUTO_INCREMENT PRIMARY KEY,
            user_id INT,
            token VARCHAR(255),
            expires_at DATETIME,
            used BOOLEAN DEFAULT 0,
            created_at DATETIME,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        ) ENGINE=InnoDB;
        """))
    print("✅ Database tables ensured.")

def create_user(name, email, username, password, role):
    hashed = generate_password_hash(password)
    now = datetime.utcnow()
    with engine.begin() as conn:
        conn.execute(text("""
        INSERT INTO users (name,email,username,password_hash,role,created_at)
        VALUES (:n,:e,:u,:p,:r,:c)
        """), {"n":name,"e":email,"u":username,"p":hashed,"r":role,"c":now})

def get_user_by_username_or_email(identifier):
    with engine.begin() as conn:
        r = conn.execute(text("SELECT * FROM users WHERE username=:id OR email=:id"), {"id":identifier})
        row = r.mappings().first()
        return dict(row) if row else None

def check_user_credentials(identifier,password):
    u=get_user_by_username_or_email(identifier)
    if not u: return None
    return u if check_password_hash(u["password_hash"],password) else None

def get_user_by_id(uid):
    with engine.begin() as conn:
        r=conn.execute(text("SELECT * FROM users WHERE id=:i"),{"i":uid})
        row=r.mappings().first()
        return dict(row) if row else None

def add_medical_record(pid,desc,files_json=None,ai_output=None):
    now=datetime.utcnow()
    with engine.begin() as conn:
        conn.execute(text("""
        INSERT INTO medical_records (patient_id,description,files_json,ai_output,created_at)
        VALUES (:pid,:d,:f,:a,:c)
        """),{"pid":pid,"d":desc,"f":json.dumps(files_json or []),"a":ai_output,"c":now})

def get_medical_records_for_patient(pid):
    with engine.begin() as conn:
        res=conn.execute(text("SELECT * FROM medical_records WHERE patient_id=:p ORDER BY created_at DESC"),{"p":pid})
        rows=[dict(r) for r in res.mappings().all()]
        for r in rows: r["files"]=json.loads(r.get("files_json") or "[]")
        return rows

def get_all_patients():
    with engine.begin() as conn:
        res=conn.execute(text("SELECT * FROM users WHERE role='patient' ORDER BY created_at DESC"))
        return [dict(r) for r in res.mappings().all()]

def add_prescription(pid,did,txt):
    now=datetime.utcnow()
    with engine.begin() as conn:
        conn.execute(text("""
        INSERT INTO prescriptions (patient_id,doctor_id,prescription_text,created_at)
        VALUES (:p,:d,:t,:c)
        """),{"p":pid,"d":did,"t":txt,"c":now})

def get_prescriptions_for_patient(pid):
    with engine.begin() as conn:
        res=conn.execute(text("""
        SELECT p.*, d.name AS doctor_name
        FROM prescriptions p
        LEFT JOIN users d ON p.doctor_id=d.id
        WHERE p.patient_id=:p ORDER BY p.created_at DESC
        """),{"p":pid})
        return [dict(r) for r in res.mappings().all()]
