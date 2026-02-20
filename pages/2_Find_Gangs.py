import streamlit as st
from utils.db import SessionLocal, User, Gang, GangMember

# Authentication check
if "authenticated" not in st.session_state or not st.session_state["authenticated"]:
    st.warning("กรุณาเข้าสู่ระบบก่อนใช้งาน")
    st.stop()

st.set_page_config(page_title="ค้นหาก๊วน | Bad Gang", page_icon="🔍")

db = SessionLocal()
user_id = st.session_state["user"]["id"]
is_owner = st.session_state["user"]["is_owner"]

st.title("🏸 ค้นหาก๊วนของคุณ")

# Owner: Create Gang
if is_owner:
    with st.expander("➕ สร้างก๊วนใหม่"):
        with st.form("create_gang_form"):
            name = st.text_input("ชื่อก๊วน")
            location = st.text_input("สนาม/สถานที่")
            schedule = st.text_input("วันและเวลา (เช่น พุธ 19:00 - 21:00)")
            field_price = st.number_input("ค่าสนาม (ราคารวมต่อวัน)", value=400.0)
            shuttle_price = st.number_input("ราคาลูกแบด (ต่อลูก)", value=80.0)
            
            if st.form_submit_button("สร้างก๊วน (ค่าระบบ 100 บาท/เดือน)"):
                new_gang = Gang(
                    owner_id=user_id,
                    name=name,
                    location=location,
                    schedule=schedule,
                    field_price=field_price,
                    shuttle_price=shuttle_price
                )
                db.add(new_gang)
                db.flush() # Get ID
                # Automatic join as Admin
                membership = GangMember(user_id=user_id, gang_id=new_gang.id, role="Admin")
                db.add(membership)
                db.commit()
                st.success(f"สร้างก๊วน '{name}' สำเร็จแล้ว!")
                st.rerun()

# Player: Search Gangs
st.header("🌍 ก๊วนที่เปิดรับสมาชิก")
search_query = st.text_input("ค้นหาจากชื่อก๊วนหรือสถานที่")

gangs_query = db.query(Gang)
if search_query:
    gangs_query = gangs_query.filter((Gang.name.ilike(f"%{search_query}%")) | (Gang.location.ilike(f"%{search_query}%")))

gangs = gangs_query.all()

if not gangs:
    st.info("ไม่พบก๊วนที่ตรงกับการค้นหา")
else:
    for g in gangs:
        with st.container():
            st.markdown(f"""
            <div style="background: rgba(255,255,255,0.05); padding: 20px; border-radius:15px; border: 1px solid rgba(255,255,255,0.1); margin-bottom: 20px;">
                <h3 style="margin-bottom:0;">{g.name}</h3>
                <p style="color: #bbb;">📍 {g.location} | ⏰ {g.schedule}</p>
                <p>💰 ค่าสนาม: {g.field_price} บาท | ค่าลูก: {g.shuttle_price} บาท</p>
            </div>
            """, unsafe_allow_html=True)
            
            # Check if already a member
            is_member = db.query(GangMember).filter(GangMember.user_id == user_id, GangMember.gang_id == g.id).first()
            
            if is_member:
                st.button("เข้าร่วมแล้ว", key=f"join_{g.id}", disabled=True)
            else:
                if st.button("ขอเข้าร่วมก๊วน", key=f"join_{g.id}"):
                    # Check limit of 3 gangs
                    count = db.query(GangMember).filter(GangMember.user_id == user_id).count()
                    if count >= 3:
                        st.error("คุณสามารถร่วมก๊วนได้สูงสุด 3 ก๊วนเท่านั้น")
                    else:
                        new_member = GangMember(user_id=user_id, gang_id=g.id, role="Member")
                        db.add(new_member)
                        db.commit()
                        st.success(f"ส่งคำขอเข้าร่วมก๊วน {g.name} สำเร็จ!")
                        st.rerun()
