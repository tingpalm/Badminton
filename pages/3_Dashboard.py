import streamlit as st
from utils.db import SessionLocal, User, Gang, GangMember, Session, CheckIn, Game, GamePlayer, Financial
import datetime

# Authentication check
if "authenticated" not in st.session_state or not st.session_state["authenticated"]:
    st.warning("กรุณาเข้าสู่ระบบก่อนใช้งาน")
    st.stop()

st.set_page_config(page_title="หน้าควบคุม | Bad Gang", page_icon="📈", layout="wide")

db = SessionLocal()
user_id = st.session_state["user"]["id"]
is_owner = st.session_state["user"]["is_owner"]

# Helper: Get active session for a gang
def get_active_session(gang_id):
    return db.query(Session).filter(Session.gang_id == gang_id, Session.status == "Open").first()

st.title("🏟️ หน้าควบคุม / สถานะปัจจุบัน")

# Selection: Which gang are we looking at?
my_gangs_ids = [m.gang_id for m in db.query(GangMember).filter(GangMember.user_id == user_id).all()]
my_gangs = db.query(Gang).filter(Gang.id.in_(my_gangs_ids)).all()

if not my_gangs:
    st.info("คุณยังไม่ได้ร่วมก๊วนใดๆ กรุณาไปที่ 'ค้นหาก๊วน' เพื่อเข้าร่วมก๊วนครับ")
    st.stop()

selected_gang_name = st.selectbox("เลือกก๊วน", [g.name for g in my_gangs])
gang = next(g for g in my_gangs if g.name == selected_gang_name)
active_session = get_active_session(gang.id)

# SESSION MANAGEMENT
if is_owner and gang.owner_id == user_id:
    if not active_session:
        st.subheader("🚀 เริ่มกิจกรรมวันใหม่")
        with st.form("start_session"):
            p_type = st.radio("รูปแบบการคิดเงิน", ["รายเกม (PerGame)", "เหมารวม (Flat)"])
            p_type_code = "PerGame" if "PerGame" in p_type else "Flat"
            if st.form_submit_button("เปิดเซสชันสำหรับวันนี้"):
                active_session = Session(gang_id=gang.id, pricing_type=p_type_code)
                db.add(active_session)
                db.commit()
                st.success("เปิดเซสชันเรียบร้อยแล้ว!")
                st.rerun()
    else:
        if st.sidebar.button("🔴 ปิดเซสชันวันนี้"):
            active_session.status = "Closed"
            db.commit()
            st.success("ปิดเซสชันเรียบร้อยแล้ว!")
            st.rerun()

from utils.finance import calculate_player_bill
from utils.matchmaking import balance_teams

# IF SESSION IS OPEN
if active_session:
    st.info(f"📅 วันที่: {active_session.date.strftime('%Y-%m-%d')} | รูปแบบการคิดเงิน: {'รายเกม' if active_session.pricing_type == 'PerGame' else 'เหมารวม'}")
    
    # 1. CHECK-IN
    is_checked_in = db.query(CheckIn).filter(CheckIn.session_id == active_session.id, CheckIn.user_id == user_id).first()
    if not is_checked_in:
        if st.button("✅ เช็คอิน (Check-in) ตอนนี้"):
            new_checkin = CheckIn(session_id=active_session.id, user_id=user_id)
            db.add(new_checkin)
            db.add(Financial(session_id=active_session.id, user_id=user_id)) # Initialize financial entry
            db.commit()
            st.success("เช็คอินสำเร็จ!")
            st.rerun()
    
    # Dashboard Content
    tab1, tab2, tab3 = st.tabs(["🎮 สนามและการแข่งขัน", "👥 ผู้เล่นที่มาแล้ว", "💰 สรุปค่าใช้จ่าย"])
    
    with tab1:
        st.header("สถานะสนาม (Courts)")
        active_games = db.query(Game).filter(Game.session_id == active_session.id, Game.status == "Playing").all()
        
        cols = st.columns(3)
        for i in range(3):
            with cols[i]:
                st.markdown(f"### สนาม {i+1}")
                court_game = next((g for g in active_games if g.court_no == i+1), None)
                if court_game:
                    players = db.query(GamePlayer).filter(GamePlayer.game_id == court_game.id).all()
                    team_a = [db.query(User).get(p.user_id).username for p in players if p.team == 'A']
                    team_b = [db.query(User).get(p.user_id).username for p in players if p.team == 'B']
                    st.write(f"**{court_game.game_type}**")
                    st.write(" vs ".join([" & ".join(team_a), " & ".join(team_b)]))
                    st.write(f"⏱️ เริ่มเมื่อ: {court_game.start_time.strftime('%H:%M')}")
                    
                    if is_owner:
                        shuttles = st.number_input("เบิกลูกแบด (จำนวน)", min_value=0, value=court_game.shuttles_used, key=f"shuttle_{court_game.id}")
                        if st.button("จบเกม", key=f"finish_{court_game.id}"):
                            court_game.status = "Finished"
                            court_game.end_time = datetime.datetime.utcnow()
                            court_game.shuttles_used = shuttles
                            db.commit()
                            # Recalculate bills
                            bills = calculate_player_bill(db, active_session.id)
                            for pid, amt in bills.items():
                                fin = db.query(Financial).filter(Financial.session_id == active_session.id, Financial.user_id == pid).first()
                                if fin: fin.amount = amt
                            db.commit()
                            st.rerun()
                else:
                    st.write("📭 ว่าง")
                    if is_owner:
                        if st.button(f"เปิดเกมใหม่ที่สนาม {i+1}", key=f"open_court_{i+1}"):
                            st.session_state["creating_game_on_court"] = i+1
                            st.rerun()
        
        if is_owner and "creating_game_on_court" in st.session_state:
            court_no = st.session_state["creating_game_on_court"]
            st.divider()
            st.subheader(f"เปิดเกมใหม่ที่สนาม {court_no}")
            
            checked_in_players = [c.user_id for c in db.query(CheckIn).filter(CheckIn.session_id == active_session.id).all()]
            players_in_games = [p.user_id for p in db.query(GamePlayer).join(Game).filter(Game.session_id == active_session.id, Game.status == "Playing").all()]
            available_player_ids = [pid for pid in checked_in_players if pid not in players_in_games]
            available_players = db.query(User).filter(User.id.in_(available_player_ids)).all()
            
            p_names = {u.username: u.id for u in available_players}
            
            game_type = st.radio("ประเภทเกม", ["1-1", "2-2", "3-3"], index=1, horizontal=True)
            required_players = {"1-1": 2, "2-2": 4, "3-3": 6}[game_type]
            
            mode = st.radio("รูปแบบการจัดทีม", ["จัดเอง (Manual)", "สุ่มทีม (Auto-Balance)"])
            
            selected_a = []
            selected_b = []
            
            if mode == "จัดเอง (Manual)":
                selected_a = st.multiselect("ทีม A", p_names.keys())
                selected_b = st.multiselect("ทีม B", p_names.keys())
            else:
                players_for_auto = st.multiselect(f"เลือกผู้เล่น {required_players} คน", p_names.keys())
                if len(players_for_auto) == required_players:
                    if st.button("สุ่มทีม"):
                        team_a_objs, team_b_objs = balance_teams([db.query(User).get(p_names[name]) for name in players_for_auto])
                        selected_a = [u.username for u in team_a_objs]
                        selected_b = [u.username for u in team_b_objs]
                        st.session_state["auto_selected_a"] = selected_a
                        st.session_state["auto_selected_b"] = selected_b
                
                selected_a = st.session_state.get("auto_selected_a", [])
                selected_b = st.session_state.get("auto_selected_b", [])
                
                if selected_a and selected_b:
                    st.write(f"ทีม A: {' & '.join(selected_a)}")
                    st.write(f"ทีม B: {' & '.join(selected_b)}")

            if st.button("เริ่มการแข่งขัน"):
                if len(selected_a) + len(selected_b) != required_players:
                    st.error(f"กรุณาเลือกผู้เล่นให้ครบ {required_players} คน สำหรับเกมประเภท {game_type}")
                else:
                    new_game = Game(session_id=active_session.id, court_no=court_no, game_type=game_type)
                    db.add(new_game)
                    db.flush()
                    for p_name in selected_a:
                        db.add(GamePlayer(game_id=new_game.id, user_id=p_names[p_name], team='A'))
                    for p_name in selected_b:
                        db.add(GamePlayer(game_id=new_game.id, user_id=p_names[p_name], team='B'))
                    db.commit()
                    if "auto_selected_a" in st.session_state: del st.session_state["auto_selected_a"]
                    if "auto_selected_b" in st.session_state: del st.session_state["auto_selected_b"]
                    del st.session_state["creating_game_on_court"]
                    st.rerun()

    with tab2:
        st.header("ผู้เล่นที่มาสนามแล้ว")
        checkins = db.query(CheckIn).filter(CheckIn.session_id == active_session.id).all()
        for ci in checkins:
            u = db.query(User).get(ci.user_id)
            games_played = db.query(GamePlayer).join(Game).filter(Game.session_id == active_session.id, GamePlayer.user_id == u.id).count()
            st.write(f"👤 {u.username} ({u.skill_category} {u.skill_level}) | เล่นไปแล้ว: {games_played} เกม")

    with tab3:
        st.header("สถานะการจ่ายเงิน")
        financials = db.query(Financial).filter(Financial.session_id == active_session.id).all()
        
        for fin in financials:
            u = db.query(User).get(fin.user_id)
            cols = st.columns([2, 1, 1, 1])
            with cols[0]:
                st.write(f"**{u.username}**")
            with cols[1]:
                st.write(f"{fin.amount:.2f} บาท")
            with cols[2]:
                status_text = "🔴 รอดำเนินการ" if fin.status == "Pending" else "🟡 แจ้งชำระแล้ว" if fin.status == "Requesting" else "🟢 ชำระแล้ว"
                st.write(status_text)
            with cols[3]:
                if u.id == user_id and fin.status == "Pending":
                    if st.button("แจ้งจ่ายเงิน", key=f"pay_{fin.id}"):
                        fin.status = "Requesting"
                        db.commit()
                        st.rerun()
                elif is_owner and fin.status == "Requesting":
                    if st.button("ยืนยัน", key=f"confirm_{fin.id}"):
                        fin.status = "Paid"
                        db.commit()
                        st.rerun()

else:
    st.info("วันนี้ก๊วนยังไม่ได้เปิดกิจกรรมครับ")
