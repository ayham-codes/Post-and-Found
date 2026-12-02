"""Create demo accounts and a sample brand. Run from backend/:  python seed.py"""
from app import db
from app.auth import hash_password

DEMO = [("admin@example.com", "Platform Admin", "Admin@1234", "admin"),
        ("owner@example.com", "Mona Hassan", "Demo@1234", "owner")]

def main() -> None:
    db.init_db()
    with db.get_conn() as c:
        for email, name, pw, role in DEMO:
            if not c.execute("SELECT 1 FROM users WHERE email=?", (email,)).fetchone():
                c.execute("INSERT INTO users(email,full_name,password_hash,role) VALUES (?,?,?,?)",
                          (email, name, hash_password(pw), role))
        owner = c.execute("SELECT id FROM users WHERE email=?", (DEMO[1][0],)).fetchone()["id"]
        if not c.execute("SELECT 1 FROM brands WHERE user_id=?", (owner,)).fetchone():
            c.execute("INSERT INTO brands(user_id,name,industry,description,target_audience,tone,languages,location,"
                      "monthly_budget_egp) VALUES (?,?,?,?,?,?,?,?,?)",
                      (owner, "Sweet Corner Bakery", "Bakery & desserts",
                       "Family-run bakery in Nasr City making fresh oriental and western desserts daily since 2015.",
                       "Young families and university students in Nasr City", "Warm, friendly, playful",
                       "ar,en", "Cairo, Egypt", 3000))
    print("Seeded. Owner: owner@example.com / Demo@1234 | Admin: admin@example.com / Admin@1234")

if __name__ == "__main__":
    main()
