import streamlit as st
import pandas as pd
from datetime import datetime

# ==========================================
# 0. UI/UX Styling & CSS Injection
# ==========================================
def apply_custom_css():
    st.markdown("""
    <style>
        /* Style the metric cards */
        [data-testid="stMetric"] {
            background-color: #1e1e1e;
            padding: 15px;
            border-radius: 10px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
            border: 1px solid #333;
        }
        /* Custom Parking Slot Cards */
        .slot-available {
            background-color: #0f5132;
            color: #d1e7dd;
            padding: 20px;
            border-radius: 12px;
            text-align: center;
            font-size: 18px;
            font-weight: bold;
            box-shadow: 0 4px 6px rgba(0,0,0,0.2);
            margin-bottom: 15px;
            border: 2px solid #28a745;
        }
        .slot-occupied {
            background-color: #842029;
            color: #f8d7da;
            padding: 20px;
            border-radius: 12px;
            text-align: center;
            font-size: 18px;
            font-weight: bold;
            box-shadow: 0 4px 6px rgba(0,0,0,0.2);
            margin-bottom: 15px;
            border: 2px solid #dc3545;
        }
        /* Center login box */
        .login-box {
            max-width: 400px;
            margin: 0 auto;
        }
    </style>
    """, unsafe_allow_html=True)

# ==========================================
# 1. Mock Database Initialization
# ==========================================
def init_db():
    if 'users' not in st.session_state:
        st.session_state.users = {
            'admin': {'password': 'admin', 'role': 'admin'},
            'user1': {'password': 'user', 'role': 'user'},
            'user2': {'password': 'user', 'role': 'user'}
        }
    
    if 'slots' not in st.session_state:
        # Added more slots for a better grid visual
        st.session_state.slots = {
            'A1': {'status': 'Available', 'booked_by': None},
            'A2': {'status': 'Available', 'booked_by': None},
            'A3': {'status': 'Available', 'booked_by': None},
            'B1': {'status': 'Available', 'booked_by': None},
            'B2': {'status': 'Available', 'booked_by': None},
            'B3': {'status': 'Available', 'booked_by': None},
        }
        
    if 'logs' not in st.session_state:
        st.session_state.logs = []

    if 'logged_in' not in st.session_state:
        st.session_state.logged_in = False
        st.session_state.current_user = None
        st.session_state.role = None

# ==========================================
# 2. Authentication Logic
# ==========================================
def login(username, password):
    users = st.session_state.users
    if username in users and users[username]['password'] == password:
        st.session_state.logged_in = True
        st.session_state.current_user = username
        st.session_state.role = users[username]['role']
        st.toast(f"Welcome back, {username}!", icon="👋")
        st.rerun()
    else:
        st.error("Invalid Username or Password")

def logout():
    st.session_state.logged_in = False
    st.session_state.current_user = None
    st.session_state.role = None
    st.rerun()

# ==========================================
# 3. Visual Grid Component
# ==========================================
def render_parking_grid():
    st.markdown("### 🚘 Live Parking Lot View")
    cols = st.columns(3) # 3 columns for the grid
    
    for i, (slot, details) in enumerate(st.session_state.slots.items()):
        with cols[i % 3]:
            if details['status'] == 'Available':
                st.markdown(f"<div class='slot-available'><h2>{slot}</h2>🟢 Available</div>", unsafe_allow_html=True)
            else:
                st.markdown(f"<div class='slot-occupied'><h2>{slot}</h2>🔴 Occupied<br><small>({details['booked_by']})</small></div>", unsafe_allow_html=True)

# ==========================================
# 4. User Dashboard
# ==========================================
def user_dashboard():
    st.title(f"Dashboard: {st.session_state.current_user}")
    st.divider()
    
    render_parking_grid()
    st.divider()

    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📍 Book a Slot")
        with st.container(border=True):
            available_slots = [slot for slot, details in st.session_state.slots.items() if details['status'] == 'Available']
            
            if available_slots:
                selected_slot = st.selectbox("Choose your preferred slot:", available_slots)
                if st.button("Reserve Slot", type="primary", use_container_width=True):
                    st.session_state.slots[selected_slot]['status'] = 'Occupied'
                    st.session_state.slots[selected_slot]['booked_by'] = st.session_state.current_user
                    
                    st.session_state.logs.append({
                        'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                        'user': st.session_state.current_user,
                        'action': 'Booked',
                        'slot': selected_slot
                    })
                    st.success(f"Slot {selected_slot} reserved!")
                    st.rerun()
            else:
                st.info("No slots available at the moment.")

    with col2:
        st.subheader("🔑 My Active Bookings")
        with st.container(border=True):
            my_slots = [slot for slot, details in st.session_state.slots.items() if details['booked_by'] == st.session_state.current_user]
            
            if my_slots:
                for slot in my_slots:
                    st.markdown(f"**Slot {slot}** is currently yours.")
                    if st.button(f"Release {slot}", key=f"release_{slot}", use_container_width=True):
                        st.session_state.slots[slot]['status'] = 'Available'
                        st.session_state.slots[slot]['booked_by'] = None
                        
                        st.session_state.logs.append({
                            'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                            'user': st.session_state.current_user,
                            'action': 'Released',
                            'slot': slot
                        })
                        st.success(f"Slot {slot} freed up!")
                        st.rerun()
            else:
                st.info("You have no active reservations.")

# ==========================================
# 5. Admin Dashboard
# ==========================================
def admin_dashboard():
    st.title("🛡️ Admin Command Center")
    
    # Top Metrics Row
    total = len(st.session_state.slots)
    occupied = sum(1 for details in st.session_state.slots.values() if details['status'] == 'Occupied')
    available = total - occupied
    occupancy_rate = (occupied / total) * 100 if total > 0 else 0

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Capacity", total)
    col2.metric("Available Slots", available)
    col3.metric("Occupied Slots", occupied)
    col4.metric("Occupancy Rate", f"{occupancy_rate:.1f}%")
    
    st.divider()

    tabs = st.tabs(["🗺️ Live Map & Inventory", "➕ Manage Slots", "📜 System Logs"])
    
    with tabs[0]:
        render_parking_grid()
        st.subheader("Inventory Data")
        df_slots = pd.DataFrame([
            {"Slot ID": slot, "Status": details['status'], "Occupant": details['booked_by'] if details['booked_by'] else "None"}
            for slot, details in st.session_state.slots.items()
        ])
        st.dataframe(df_slots, use_container_width=True, hide_index=True)

    with tabs[1]:
        st.subheader("Expand Parking Lot")
        with st.form("add_slot_form", clear_on_submit=True):
            new_slot = st.text_input("Enter New Slot ID (e.g., C1):")
            submitted = st.form_submit_button("Create Slot", type="primary")
            
            if submitted:
                if new_slot.strip() == "":
                    st.error("Slot ID cannot be blank.")
                elif new_slot.strip() in st.session_state.slots:
                    st.error("This Slot ID already exists.")
                else:
                    st.session_state.slots[new_slot.strip()] = {'status': 'Available', 'booked_by': None}
                    st.success(f"Slot {new_slot} successfully added!")
                    st.rerun()

    with tabs[2]:
        st.subheader("Global Activity Log")
        if st.session_state.logs:
            df_logs = pd.DataFrame(st.session_state.logs)
            st.dataframe(df_logs, use_container_width=True, hide_index=True)
        else:
            st.info("System is quiet. No logs yet.")

# ==========================================
# 6. Main Application Flow
# ==========================================
def main():
    st.set_page_config(page_title="Smart Park", page_icon="🅿️", layout="wide")
    apply_custom_css()
    init_db()

    if not st.session_state.logged_in:
        # Centered Login UI
        col1, col2, col3 = st.columns([1, 1, 1])
        with col2:
            st.markdown("<br><br><br>", unsafe_allow_html=True)
            st.markdown("<h1 style='text-align: center;'>🅿️ Smart Park</h1>", unsafe_allow_html=True)
            st.markdown("<p style='text-align: center; color: gray;'>Sign in to manage your parking.</p>", unsafe_allow_html=True)
            
            with st.form("login_form"):
                user = st.text_input("Username", placeholder="admin or user1")
                pw = st.text_input("Password", type="password", placeholder="admin or user")
                submitted = st.form_submit_button("Secure Login", use_container_width=True)
                
                if submitted:
                    login(user, pw)
                    
            with st.expander("Default Credentials"):
                st.write("**Admin:** admin / admin")
                st.write("**User:** user1 / user")
    else:
        # Sidebar for logged-in users
        with st.sidebar:
            st.title("🅿️ Smart Park")
            st.markdown(f"**Logged in as:** `{st.session_state.current_user}`")
            st.markdown(f"**Role:** `{st.session_state.role.capitalize()}`")
            if st.button("Logout", use_container_width=True):
                logout()

        # Routing based on role
        if st.session_state.role == 'admin':
            admin_dashboard()
        elif st.session_state.role == 'user':
            user_dashboard()

if __name__ == "__main__":
    main()