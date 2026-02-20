import streamlit as st
from utils.db import SessionLocal, User, GangMember, Gang
from utils.auth import hash_password

# Authentication check
if "authenticated" not in st.session_state or not st.session_state["authenticated"]:
    st.warning("กรุณาเข้าสู่ระบบก่อนใช้งาน")
    st.stop()

st.set_page_config(page_title="โปรไฟล์ | Bad Gang", page_icon="👤")

st.markdown("""
<style>
    .profile-header {
        background: linear-gradient(135deg, #6a11cb 0%, #2575fc 100%);
        padding: 40px;
        border-radius: 20px;
        text-align: center;
        color: white;
        margin-bottom: 30px;
    }
    .skill-badge {
        display: inline-block;
        padding: 5px 15px;
        border-radius: 50px;
        background: rgba(255, 255, 255, 0.2);
        border: 1px solid rgba(255, 255, 255, 0.3);
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)

db = SessionLocal()
user_id = st.session_state["user"]["id"]
user = db.query(User).filter(User.id == user_id).first()

st.markdown(f"""
<div class="profile-header">
    <h1>{user.username}</h1>
    <div class="skill-badge">ระดับ: {user.skill_category or 'N/A'} {user.skill_level if user.skill_level > 0 else ''}</div>
</div>
""", unsafe_allow_html=True)

# Profile Editing
with st.expander("📝 แก้ไขโปรไฟล์"):
    new_username = st.text_input("ชื่อผู้ใช้งาน", value=user.username)
    skill_cat = st.selectbox("หมวดหมู่ระดับฝีมือ", ["N/A", "Amateur", "Professional"], index=["N/A", "Amateur", "Professional"].index(user.skill_category or "N/A"))
    skill_lvl = st.slider("ระดับฝีมือ (1=สูงสุด, 5=ต่ำสุด)", 1, 5, value=user.skill_level if user.skill_level > 0 else 5)
    
    if st.button("อัปเดตโปรไฟล์"):
        user.username = new_username
        user.skill_category = skill_cat
        user.skill_level = skill_lvl
        db.commit()
        st.success("อัปเดตโปรไฟล์เรียบร้อยแล้ว!")
        st.session_state["user"]["username"] = new_username
        st.rerun()

# Affiliations
st.header("🏢 ก๊วนของฉัน")
affiliations = db.query(GangMember).filter(GangMember.user_id == user_id).all()

if not affiliations:
    st.info("คุณยังไม่ได้เข้าร่วมก๊วนใดๆ")
else:
    cols = st.columns(3)
    for i, aff in enumerate(affiliations):
        gang = db.query(Gang).filter(Gang.id == aff.gang_id).first()
        with cols[i % 3]:
            st.markdown(f"""
            <div style="background: rgba(255,255,255,0.05); padding: 20px; border-radius:15px; border: 1px solid rgba(255,255,255,0.1);">
                <h3>{gang.name}</h3>
                <p>บทบาท: {'หัวหน้า' if aff.role == 'Admin' else 'สมาชิก'}</p>
            </div>
            """, unsafe_allow_html=True)

# Guarantee System
st.header("🛡️ การรับรองฝีมือ (Skill Verification)")
if user.skill_category == "N/A":
    st.warning("ระดับฝีมือของคุณยังไม่ได้รับการรับรอง กรุณาให้สมาชิกที่รับรองแล้วช่วยยืนยันระดับฝีมือให้ครับ")
    guarantor_id = st.number_input("รหัสผู้รับรอง (ถามเพื่อนของคุณเพื่อขอ ID)", step=1)
    if st.button("ส่งคำขอการรับรอง"):
        # Logic for guarantee request
        st.info("ส่งคำขอไปยังผู้รับรองแล้ว...")
else:
    guarantor = db.query(User).filter(User.id == user.guarantor_id).first()
    if guarantor:
        st.success(f"รับรองโดย: {guarantor.username}")
    else:
        st.info("รับรองโดยระบบ")
