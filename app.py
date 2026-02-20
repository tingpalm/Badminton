import streamlit as st
from utils.db import init_db, get_db

# Page config
st.set_page_config(
    page_title="Bad Gang App",
    page_icon="🏸",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom CSS for Premium Look
st.markdown("""
<style>
    .main {
        background-color: #0e1117;
        color: #ffffff;
    }
    .stButton>button {
        border-radius: 20px;
        background-image: linear-gradient(to right, #6a11cb 0%, #2575fc 100%);
        color: white;
        border: none;
    }
    .stTextInput>div>div>input {
        border-radius: 10px;
    }
    .glass-card {
        background: rgba(255, 255, 255, 0.05);
        backdrop-filter: blur(10px);
        border-radius: 15px;
        padding: 20px;
        border: 1px solid rgba(255, 255, 255, 0.1);
    }
</style>
""", unsafe_allow_html=True)

# Initialize DB
init_db()

# Session State for Auth
if "authenticated" not in st.session_state:
    st.session_state["authenticated"] = False
if "user" not in st.session_state:
    st.session_state["user"] = None

from utils.db import init_db, SessionLocal
from utils.auth import authenticate_user, create_user, check_username_exists

# ... (CSS and initialization code) ...

def main():
    st.sidebar.title("🏸 Bad Gang")
    db = SessionLocal()
    
    if not st.session_state["authenticated"]:
        login_tab, signup_tab = st.tabs(["เข้าสู่ระบบ", "สมัครสมาชิก"])
        
        with login_tab:
            st.header("เข้าสู่ระบบ")
            username = st.text_input("ชื่อผู้ใช้งาน", key="login_username")
            password = st.text_input("รหัสผ่าน", type="password", key="login_password")
            if st.button("เข้าสู่ระบบ"):
                user = authenticate_user(db, username, password)
                if user:
                    st.success(f"ยินดีต้อนรับกลับมา, {user.username}!")
                    st.session_state["authenticated"] = True
                    st.session_state["user"] = {
                        "id": user.id,
                        "username": user.username,
                        "role": "หัวหน้าก๊วน" if user.is_owner else "ผู้เล่น",
                        "is_owner": user.is_owner
                    }
                    st.rerun()
                else:
                    st.error("ชื่อผู้ใช้หรือรหัสผ่านไม่ถูกต้อง")
                    
        with signup_tab:
            st.header("สร้างบัญชีใหม่")
            new_username = st.text_input("ชื่อผู้ใช้งานใหม่")
            new_password = st.text_input("รหัสผ่านใหม่", type="password")
            role = st.selectbox("บทบาท", ["ผู้เล่น", "หัวหน้าก๊วน"])
            if st.button("สมัครสมาชิก"):
                if not new_username or not new_password:
                    st.error("กรุณากรอกข้อมูลให้ครบถ้วน")
                elif check_username_exists(db, new_username):
                    st.error("ชื่อผู้ใช้นี้มีผู้ใช้งานแล้ว")
                else:
                    is_owner = (role == "หัวหน้าก๊วน")
                    create_user(db, new_username, new_password, is_owner)
                    st.success("สร้างบัญชีสำเร็จ! คุณสามารถเข้าสู่ระบบได้แล้ว")

    else:
        st.sidebar.success(f"เข้าสู่ระบบโดย: {st.session_state['user']['username']}")
        if st.sidebar.button("ออกจากระบบ"):
            st.session_state["authenticated"] = False
            st.session_state["user"] = None
            st.rerun()
            
        # Main Dashboard
        st.title("🏸 ยินดีต้อนรับสู่ Bad Gang")
        
        cols = st.columns(2)
        with cols[0]:
            st.markdown("""
            <div class="glass-card">
                <h3>🔥 ท้าดวล (Challenging)</h3>
                <p>นัดเพื่อนเล่นเอง เก็บแต้ม และสถิติส่วนตัว</p>
                <button style="width:100%; padding:10px; border-radius:10px; background: #6a11cb; color:white; border:none; cursor:pointer;">เล่นเลย!</button>
            </div>
            """, unsafe_allow_html=True)
            if st.button("เข้าหน้าควบคุม (Dashboard)", use_container_width=True):
                st.switch_page("pages/3_Dashboard.py")

        with cols[1]:
            st.markdown("""
            <div class="glass-card">
                <h3>👥 เข้าร่วมก๊วน (Join Gang)</h3>
                <p>ลงเล่นกับก๊วนโปรด หรือหาก๊วนใหม่ในสนามใกล้คุณ</p>
                <button style="width:100%; padding:10px; border-radius:10px; background: #2575fc; color:white; border:none; cursor:pointer;">ค้นหาก๊วน</button>
            </div>
            """, unsafe_allow_html=True)
            if st.button("ค้นหาก๊วน (Find Gangs)", use_container_width=True):
                st.switch_page("pages/2_Find_Gangs.py")

if __name__ == "__main__":
    main()
