import streamlit as st
import pyrebase
import time

# ------------------ Firebase Config ------------------
firebaseConfig = {
    "apiKey":
    "AIzaSyDRGPQkkS6jGvfJvq2VB0bsE3d4XYli8-Y",
    "authDomain":
    "chatting-app-f460b.firebaseapp.com",
    "databaseURL":
    "https://chatting-app-f460b-default-rtdb.firebaseio.com/",
    "projectId":
    "chatting-app-f460b",
    "storageBucket":
    "chatting-app-f460b.firebasestorage.app",
    "messagingSenderId":
    "640213481787",
    "appId":
    "1:640213481787:web:9828409a587dc85e3f9f1e"
}

firebase = pyrebase.initialize_app(firebaseConfig)
auth = firebase.auth()
db = firebase.database()

# ------------------ SESSION STATE ------------------
if "user" not in st.session_state:
    st.session_state.user = None

# ------------------ SIGN IN ------------------
def sign_in(email, password):
    try:
        user = auth.sign_in_with_email_and_password(email, password)
        st.session_state.user = user
        st.success(f"Logged in as {email}")
        return True
    except Exception as e:
        st.error("Invalid credentials. " + str(e))
        return False

# ------------------ REGISTER ------------------
def register(username, email, password):
    try:
        user = auth.create_user_with_email_and_password(email, password)
        db.child("users").child(user['localId']).set({"username": username, "email": email})
        st.success("Account created! Please log in.")
    except Exception as e:
        st.error("Error creating account. " + str(e))

# ------------------ LOGIN / REGISTER UI ------------------
if st.session_state.user is None:
    st.title("🔑 Login / Register")
    choice = st.radio("Select Option", ["Login", "Register"])

    if choice == "Register":
        username = st.text_input("Username")
        email = st.text_input("Email")
        password = st.text_input("Password", type="password")
        confirm = st.text_input("Confirm Password", type="password")
        if st.button("Register"):
            if password != confirm:
                st.error("Passwords do not match!")
            elif len(password) < 6:
                st.error("Password must be 6+ characters")
            else:
                register(username, email, password)

    if choice == "Login":
        email = st.text_input("Email", key="login_email")
        password = st.text_input("Password", type="password", key="login_pass")
        if st.button("Login"):
            sign_in(email, password)

# ------------------ CHAT UI ------------------
else:
    st.title("💬 Chat App")

    # ------------------ SIDEBAR ------------------
    user_id = st.session_state.user['localId']
    user_info = db.child("users").child(user_id).get().val()

    st.sidebar.header("Logged-in User")
    st.sidebar.write(f"**Username:** {user_info['username']}")
    st.sidebar.write(f"**Email:** {user_info['email']}")

    if st.sidebar.button("Logout"):
        st.session_state.user = None
        st.experimental_rerun()

    # ------------------ CHAT WITH SELECTED USER ------------------
    users = db.child("users").get().val()
    other_users = {uid: info['username'] for uid, info in users.items() if uid != user_id}

    if not other_users:
        st.info("No other users to chat with yet.")
    else:
        selected_user_id = st.selectbox(
            "Select user to chat",
            list(other_users.keys()),
            format_func=lambda x: other_users[x]
        )

        message = st.text_input("Type your message")
        if st.button("Send"):
            if message:
                db.child("chats").push({
                    "sender_id": user_id,
                    "receiver_id": selected_user_id,
                    "message": message,
                    "timestamp": int(time.time())
                })
                st.success("Message sent!")

        # Show chat history
        st.subheader(f"Chat with {other_users[selected_user_id]}")
        chats = db.child("chats").get().val()
        if chats:
            for chat_id, chat in chats.items():
                if (chat["sender_id"] == user_id and chat["receiver_id"] == selected_user_id) or \
                   (chat["sender_id"] == selected_user_id and chat["receiver_id"] == user_id):
                    sender_name = users[chat["sender_id"]]["username"]
                    st.write(f"**{sender_name}:** {chat['message']}")