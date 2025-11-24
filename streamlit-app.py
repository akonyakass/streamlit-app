import streamlit as st
import requests
from datetime import date


import streamlit as st
import requests
from datetime import date


DEFAULT_BASE = "https://db-assignment3-75jg.onrender.com"
st.set_page_config(page_title="Caregivers — Visual Admin", layout="wide")


def api_get(base, path, params=None):
    try:
        r = requests.get(f"{base}{path}", params=params, timeout=10)
        return r.status_code, r
    except Exception as e:
        return None, e


def api_post(base, path, json):
    try:
        r = requests.post(f"{base}{path}", json=json, timeout=10)
        return r.status_code, r
    except Exception as e:
        return None, e


def api_put(base, path, json):
    try:
        r = requests.put(f"{base}{path}", json=json, timeout=10)
        return r.status_code, r
    except Exception as e:
        return None, e


def api_delete(base, path):
    try:
        r = requests.delete(f"{base}{path}", timeout=10)
        return r.status_code, r
    except Exception as e:
        return None, e


BASE_URL = st.sidebar.text_input("API base URL", DEFAULT_BASE)
st.sidebar.title("Models")

# map friendly sidebar labels (with emoji) to internal model keys
DISPLAY_TO_MODEL = {
    "👤 User": "User",
    "🧑‍⚕️ Caregiver": "Caregiver",
    "👥 Member": "Member",
    "🏠 Address": "Address",
    "📄 Job": "Job",
    "🗂️ Job Application": "Job Application",
    "📅 Appointment": "Appointment",
}

choice = st.sidebar.radio("Select model", list(DISPLAY_TO_MODEL.keys()), index=5)
model = DISPLAY_TO_MODEL[choice]

st.sidebar.caption("Select a model to manage its records.")


# relationship diagram removed per user request — UI will focus on left nav + central forms


def color_card(title, color, content):
    st.markdown(
        f"""
        <div style='background:{color}; padding:12px; border-radius:8px; margin-bottom:8px;'>
          <h4 style='margin:0'>{title}</h4>
          <div style='opacity:0.95'>{content}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


st.markdown(
    "<style>body{background:#120a05;} .big-title{font-family:Helvetica; color:#ffd7b0; text-align:center; margin-bottom:8px;} .card{background:linear-gradient(180deg,#ff9a3c,#b34b00); padding:20px; border-radius:12px; box-shadow:0 8px 24px rgba(0,0,0,0.35); color:#FFF8F0; max-width:900px; margin:18px auto;} .muted{color:#ffd7b0; opacity:0.95}</style>",
    unsafe_allow_html=True,
)
st.markdown(
    "<h1 class='big-title'>Caregivers — Management Console</h1>", unsafe_allow_html=True
)

st.markdown("<div class='card'>", unsafe_allow_html=True)
st.markdown(
    f"<h2 style='color:#fff;margin-top:0'>{model} Management</h2>",
    unsafe_allow_html=True,
)

# main content placeholder — will be filled per model below

if model == "Member":
    color_card(
        "See Members",
        "#D6EAF8",
        "Load a table of members and their users (member_user_id, name).",
    )
    if st.button("Show members"):
        status, resp = api_get(BASE_URL, "/members/")
        if status == 200:
            st.dataframe(resp.json())
        else:
            st.error(f"{status}: {resp}")

    with st.expander("Create member"):
        mid = st.number_input("Member user id", min_value=1, value=11)
        house_rules = st.text_area("House rules")
        dep = st.text_area("Dependent description")
        if st.button("Create member"):
            payload = {
                "member_user_id": int(mid),
                "house_rules": house_rules or None,
                "dependent_description": dep or None,
            }
            s, r = api_post(BASE_URL, "/members/", payload)
            if s in (200, 201):
                st.success("Created")
                try:
                    st.json(r.json())
                except Exception:
                    st.write(r.text)
            else:
                st.error(f"{s}: {r}")

elif model == "Caregiver":
    color_card(
        "Caregivers", "#D5F5E3", "List caregivers or create a caregiver profile."
    )
    if st.button("Show caregivers"):
        s, r = api_get(BASE_URL, "/caregivers/")
        if s == 200:
            st.dataframe(r.json())
        else:
            st.error(f"{s}: {r}")
    with st.expander("Create caregiver"):
        cuid = st.number_input("Caregiver user id", min_value=1, value=1)
        ctype = st.text_input("Caregiving type (e.g. Babysitter)")
        rate = st.number_input("Hourly rate", value=0.0, format="%f")
        if st.button("Create caregiver"):
            payload = {
                "caregiver_user_id": int(cuid),
                "caregiving_type": ctype or None,
                "hourly_rate": float(rate),
            }
            s, r = api_post(BASE_URL, "/caregivers/", payload)
            if s in (200, 201):
                st.success("Created")
                st.json(r.json())
            else:
                st.error(f"{s}: {r}")

elif model == "Job":
    color_card(
        "Jobs", "#F9E79F", "Jobs are posted by members. You can list or post a job."
    )
    if st.button("Show jobs"):
        s, r = api_get(BASE_URL, "/jobs/")
        if s == 200:
            st.dataframe(r.json())
        else:
            st.error(f"{s}: {r}")
    with st.expander("Create job"):
        mid = st.number_input("Member user id", min_value=1, value=11)
        rctype = st.text_input("Required caregiving type")
        other = st.text_area("Other requirements")
        if st.button("Create job"):
            payload = {
                "member_user_id": int(mid),
                "required_caregiving_type": rctype or None,
                "other_requirements": other or None,
            }
            s, r = api_post(BASE_URL, "/jobs/", payload)
            if s in (200, 201):
                st.success("Job posted")
                st.json(r.json())
            else:
                st.error(f"{s}: {r}")

elif model == "Job Application":
    # a larger, centered form like the screenshot
    st.markdown("### Create a New Job Application")
    # get options for caregiver and job
    c_status, c_resp = api_get(BASE_URL, "/caregivers/")
    caregivers = []
    if c_status == 200:
        try:
            caregivers = [str(x.get("caregiver_user_id")) for x in c_resp.json()]
        except Exception:
            caregivers = []
    j_status, j_resp = api_get(BASE_URL, "/jobs/")
    jobs = []
    if j_status == 200:
        try:
            jobs = [str(x.get("job_id")) for x in j_resp.json()]
        except Exception:
            jobs = []

    with st.form("create_job_application"):
        st.markdown(
            "<div style='background:#071024; padding:16px; border-radius:8px;'>",
            unsafe_allow_html=True,
        )
        caregiver = st.selectbox("Caregiver ID", options=caregivers or [1, 2, 3, 4, 5])
        job = st.selectbox("Job ID", options=jobs or [1, 2, 3, 4, 5])
        message = st.text_area("Message (optional)")
        submitted = st.form_submit_button("Create Application")
        st.markdown("</div>", unsafe_allow_html=True)

    if submitted:
        payload = {"caregiver_user_id": int(caregiver), "job_id": int(job)}
        s, r = api_post(BASE_URL, "/job-applications/", payload)
        if s in (200, 201):
            st.success("Application created")
        else:
            st.error(f"{s}: {r}")

elif model == "Appointment":
    color_card(
        "Appointments", "#E8DAEF", "Appointments connect members and caregivers."
    )
    if st.button("Show appointments"):
        s, r = api_get(BASE_URL, "/appointments/")
        if s == 200:
            st.dataframe(r.json())
        else:
            st.error(f"{s}: {r}")
    with st.expander("Create appointment"):
        cuid = st.number_input("Caregiver user id", min_value=1, value=1)
        mid = st.number_input("Member user id", min_value=1, value=11)
        adate = st.date_input("Date", value=date.today())
        atime = st.text_input("Time (HH:MM)")
        hours = st.number_input("Work hours", value=1.0, format="%f")
        status_val = st.selectbox("Status", ["Confirmed", "Pending", "Cancelled"])
        if st.button("Create appointment"):
            payload = {
                "caregiver_user_id": int(cuid),
                "member_user_id": int(mid),
                "appointment_date": adate.isoformat(),
                "appointment_time": atime or None,
                "work_hours": float(hours),
                "status": status_val,
            }
            s, r = api_post(BASE_URL, "/appointments/", payload)
            if s in (200, 201):
                st.success("Appointment created")
                st.json(r.json())
            else:
                st.error(f"{s}: {r}")

elif model == "Address":
    color_card("Addresses", "#FADBD8", "Addresses belong to members.")
    if st.button("Show addresses"):
        s, r = api_get(BASE_URL, "/addresses/")
        if s == 200:
            st.dataframe(r.json())
        else:
            st.error(f"{s}: {r}")
    with st.expander("Create address"):
        mid = st.number_input("Member user id", min_value=1, value=11)
        street = st.text_input("Street")
        house = st.text_input("House number")
        town = st.text_input("Town")
        if st.button("Create address"):
            payload = {
                "member_user_id": int(mid),
                "street": street or None,
                "house_number": house or None,
                "town": town or None,
            }
            s, r = api_post(BASE_URL, "/addresses/", payload)
            if s in (200, 201):
                st.success("Address created")
                st.json(r.json())
            else:
                st.error(f"{s}: {r}")

elif model == "User":
    color_card(
        "Users",
        "#FFDACC",
        "List users or create a new user profile.",
    )
    if st.button("Show users"):
        s, r = api_get(BASE_URL, "/users/")
        if s == 200:
            st.dataframe(r.json())
        else:
            st.error(f"{s}: {r}")
    with st.expander("Create user"):
        email = st.text_input("Email")
        given = st.text_input("First name")
        sur = st.text_input("Last name")
        city = st.text_input("City")
        phone = st.text_input("Phone")
        pwd = st.text_input("Password", type="password")
        if st.button("Create user"):
            payload = {
                "email": email,
                "given_name": given,
                "surname": sur,
                "city": city or None,
                "phone_number": phone or None,
                "password": pwd,
            }
            s, r = api_post(BASE_URL, "/users/", payload)
            if s in (200, 201):
                st.success("User created")
                st.json(r.json())
            else:
                st.error(f"{s}: {r}")

# close the centered card container
st.markdown("</div>", unsafe_allow_html=True)
