import streamlit as st
from utils.db import SessionLocal, Session, Game, Financial, Gang, User
import datetime

# Authentication check
if "authenticated" not in st.session_state or not st.session_state["authenticated"]:
    st.warning("กรุณาเข้าสู่ระบบก่อนใช้งาน")
    st.stop()

st.set_page_config(page_title="ประวัติการเล่น | Bad Gang", page_icon="📜")

db = SessionLocal()
user_id = st.session_state["user"]["id"]

st.title("📜 ประวัติการเล่น (ย้อนหลัง 2 สัปดาห์)")

# Filter for last 14 days
threshold = datetime.datetime.utcnow() - datetime.timedelta(days=14)
past_sessions = db.query(Session).filter(Session.date >= threshold, Session.status == "Closed").order_by(Session.date.desc()).all()

if not past_sessions:
    st.info("ไม่พบประวัติการเล่นในรอบ 2 สัปดาห์ที่ผ่านมา")
else:
    for s in past_sessions:
        gang = db.query(Gang).get(s.gang_id)
        with st.expander(f"📅 {s.date.strftime('%Y-%m-%d')} - {gang.name}"):
            # Games
            st.subheader("รายการแข่งขัน")
            games = db.query(Game).filter(Game.session_id == s.id).all()
            for g in games:
                st.write(f"สนาม {g.court_no} | ประเภท {g.game_type} | ใช้ลูกแบด {g.shuttles_used} ลูก | เริ่ม {g.start_time.strftime('%H:%M')}")
            
            # Financials
            st.subheader("สรุปค่าใช้จ่ายของคุณ")
            fin = db.query(Financial).filter(Financial.session_id == s.id, Financial.user_id == user_id).first()
            if fin:
                st.write(f"ยอดเงินของคุณ: **{fin.amount:.2f} บาท** | สถานะ: **{fin.status}**")
            else:
                st.write("ไม่พบประวัติการชำระเงินของคุณในเซสชันนี้")
