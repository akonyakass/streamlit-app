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
        "Load a table of members and their users (member_user_id, house_rules, dependent_description).",
    )
    if st.button("Show members"):
        status, resp = api_get(BASE_URL, "/members/")
        if status == 200:
            st.dataframe(resp.json())
        else:
            st.error(f"{status}: {resp}")

    with st.expander("Create member"):
        mid = st.number_input(
            "Member user id", min_value=1, value=11, key="create_member_id"
        )
        house_rules = st.text_area("House rules", key="create_house_rules")
        dep = st.text_area("Dependent description", key="create_dep_desc")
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

    with st.expander("Update member"):
        mid = st.number_input(
            "Member user id to update", min_value=1, value=11, key="update_member_id"
        )
        house_rules = st.text_area("House rules (optional)", key="update_house_rules")
        dep = st.text_area("Dependent description (optional)", key="update_dep_desc")
        if st.button("Update member"):
            payload = {}
            if house_rules:
                payload["house_rules"] = house_rules
            if dep:
                payload["dependent_description"] = dep
            s, r = api_put(BASE_URL, f"/members/{mid}", payload)
            if s == 200:
                st.success("Member updated")
                st.json(r.json())
            else:
                st.error(f"{s}: {r}")

    with st.expander("Delete member"):
        mid = st.number_input(
            "Member user id to delete", min_value=1, value=11, key="delete_member_id"
        )
        if st.button("Delete member"):
            s, r = api_delete(BASE_URL, f"/members/{mid}")
            if s == 204:
                st.success("✅ Member deleted successfully!")
            elif s == 200:
                st.success("✅ Member deleted successfully!")
                try:
                    st.json(r.json())
                except Exception:
                    pass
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
        cuid = st.number_input(
            "Caregiver user id", min_value=1, value=1, key="create_cuid"
        )
        photo = st.text_input("Photo URL (optional)", key="create_photo")
        gender = st.selectbox(
            "Gender", ["Male", "Female", "None"], index=2, key="create_gender"
        )
        ctype = st.selectbox(
            "Caregiving type",
            ["Babysitter", "ElderlyCare", "Playmate", "None"],
            index=3,
            key="create_ctype",
        )
        rate = st.number_input("Hourly rate", value=0.0, format="%f", key="create_rate")
        if st.button("Create caregiver"):
            payload = {
                "caregiver_user_id": int(cuid),
                "photo": photo or None,
                "gender": None if gender == "None" else gender,
                "caregiving_type": None if ctype == "None" else ctype,
                "hourly_rate": float(rate) if rate else None,
            }
            s, r = api_post(BASE_URL, "/caregivers/", payload)
            if s in (200, 201):
                st.success("Created")
                st.json(r.json())
            else:
                st.error(f"{s}: {r}")

    with st.expander("Update caregiver"):
        cuid = st.number_input(
            "Caregiver user id to update", min_value=1, value=1, key="update_cuid"
        )
        photo = st.text_input("Photo URL (optional)", key="update_photo")
        gender = st.selectbox(
            "Gender (optional)",
            ["None", "Male", "Female"],
            index=0,
            key="update_gender",
        )
        ctype = st.selectbox(
            "Caregiving type (optional)",
            ["None", "Babysitter", "ElderlyCare", "Playmate"],
            index=0,
            key="update_ctype",
        )
        rate = st.number_input(
            "Hourly rate (optional)", value=0.0, format="%f", key="update_rate"
        )
        if st.button("Update caregiver"):
            payload = {}
            if photo:
                payload["photo"] = photo
            if gender != "None":
                payload["gender"] = gender
            if ctype != "None":
                payload["caregiving_type"] = ctype
            if rate:
                payload["hourly_rate"] = float(rate)
            s, r = api_put(BASE_URL, f"/caregivers/{cuid}", payload)
            if s == 200:
                st.success("Caregiver updated")
                st.json(r.json())
            else:
                st.error(f"{s}: {r}")

    with st.expander("Delete caregiver"):
        cuid = st.number_input(
            "Caregiver user id to delete",
            min_value=1,
            value=1,
            key="delete_caregiver_id",
        )
        if st.button("Delete caregiver"):
            s, r = api_delete(BASE_URL, f"/caregivers/{cuid}")
            if s == 204:
                st.success("✅ Caregiver deleted successfully!")
            elif s == 200:
                st.success("✅ Caregiver deleted successfully!")
                try:
                    st.json(r.json())
                except Exception:
                    pass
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
        mid = st.number_input(
            "Member user id", min_value=1, value=11, key="create_job_mid"
        )
        rctype = st.selectbox(
            "Required caregiving type",
            ["Babysitter", "ElderlyCare", "Playmate", "None"],
            index=3,
            key="create_job_rctype",
        )
        other = st.text_area("Other requirements", key="create_job_other")
        date_posted = st.date_input(
            "Date posted", value=date.today(), key="create_job_date"
        )
        if st.button("Create job"):
            payload = {
                "member_user_id": int(mid),
                "required_caregiving_type": None if rctype == "None" else rctype,
                "other_requirements": other or None,
                "date_posted": date_posted.isoformat(),
            }
            s, r = api_post(BASE_URL, "/jobs/", payload)
            if s in (200, 201):
                st.success("Job posted")
                st.json(r.json())
            else:
                st.error(f"{s}: {r}")

    with st.expander("Update job"):
        jid = st.number_input(
            "Job id to update", min_value=1, value=1, key="update_job_id"
        )
        mid = st.number_input(
            "Member user id (optional)", min_value=1, value=11, key="update_job_mid"
        )
        rctype = st.selectbox(
            "Required caregiving type (optional)",
            ["None", "Babysitter", "ElderlyCare", "Playmate"],
            index=0,
            key="update_job_rctype",
        )
        other = st.text_area("Other requirements (optional)", key="update_job_other")
        date_posted = st.date_input(
            "Date posted (optional)", value=date.today(), key="update_job_date"
        )
        if st.button("Update job"):
            payload = {}
            if mid:
                payload["member_user_id"] = int(mid)
            if rctype != "None":
                payload["required_caregiving_type"] = rctype
            if other:
                payload["other_requirements"] = other
            if date_posted:
                payload["date_posted"] = date_posted.isoformat()
            s, r = api_put(BASE_URL, f"/jobs/{jid}", payload)
            if s == 200:
                st.success("Job updated")
                st.json(r.json())
            else:
                st.error(f"{s}: {r}")

    with st.expander("Delete job"):
        jid = st.number_input(
            "Job id to delete", min_value=1, value=1, key="delete_job_id"
        )
        if st.button("Delete job"):
            s, r = api_delete(BASE_URL, f"/jobs/{jid}")
            if s == 204:
                st.success("✅ Job deleted successfully!")
            elif s == 200:
                st.success("✅ Job deleted successfully!")
                try:
                    st.json(r.json())
                except Exception:
                    pass
            else:
                st.error(f"{s}: {r}")

elif model == "Job Application":
    st.markdown("### Job Application Management")

    # Show all applications
    if st.button("Show job applications"):
        s, r = api_get(BASE_URL, "/job-applications/")
        if s == 200:
            st.dataframe(r.json())
        else:
            st.error(f"{s}: {r}")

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

    with st.expander("Create job application"):
        st.markdown(
            "<div style='background:#071024; padding:16px; border-radius:8px;'>",
            unsafe_allow_html=True,
        )
        caregiver = st.selectbox(
            "Caregiver ID",
            options=caregivers or [1, 2, 3, 4, 5],
            key="create_ja_caregiver",
        )
        job = st.selectbox(
            "Job ID", options=jobs or [1, 2, 3, 4, 5], key="create_ja_job"
        )
        date_applied = st.date_input(
            "Date Applied", value=date.today(), key="create_ja_date"
        )
        submitted = st.button("Create Application")
        st.markdown("</div>", unsafe_allow_html=True)

        if submitted:
            payload = {
                "caregiver_user_id": int(caregiver),
                "job_id": int(job),
                "date_applied": date_applied.isoformat(),
            }
            s, r = api_post(BASE_URL, "/job-applications/", payload)
            if s in (200, 201):
                st.success("Application created")
                st.json(r.json())
            else:
                st.error(f"{s}: {r}")

    with st.expander("Update job application"):
        caregiver = st.selectbox(
            "Caregiver ID",
            options=caregivers or [1, 2, 3, 4, 5],
            key="update_ja_caregiver",
        )
        job = st.selectbox(
            "Job ID", options=jobs or [1, 2, 3, 4, 5], key="update_ja_job"
        )
        date_applied = st.date_input(
            "Date Applied (optional)", value=date.today(), key="update_ja_date"
        )
        if st.button("Update Application"):
            payload = {}
            if date_applied:
                payload["date_applied"] = date_applied.isoformat()
            s, r = api_put(BASE_URL, f"/job-applications/{caregiver}/{job}", payload)
            if s == 200:
                st.success("Application updated")
                st.json(r.json())
            else:
                st.error(f"{s}: {r}")

    with st.expander("Delete job application"):
        caregiver_del = st.number_input(
            "Caregiver user ID", min_value=1, value=1, key="delete_ja_caregiver"
        )
        job_del = st.number_input("Job ID", min_value=1, value=1, key="delete_ja_job")
        if st.button("Delete Application"):
            s, r = api_delete(BASE_URL, f"/job-applications/{caregiver_del}/{job_del}")
            if s == 204:
                st.success("✅ Application deleted successfully!")
            elif s == 200:
                st.success("✅ Application deleted successfully!")
                try:
                    st.json(r.json())
                except Exception:
                    pass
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

    with st.expander("Read appointment by ID"):
        aid = st.number_input(
            "Appointment ID", min_value=1, value=1, key="read_appt_id"
        )
        if st.button("Read appointment"):
            s, r = api_get(BASE_URL, f"/appointments/{aid}")
            if s == 200:
                st.success("Appointment found")
                st.json(r.json())
            else:
                st.error(f"{s}: {r}")

    with st.expander("Create appointment"):
        cuid = st.number_input(
            "Caregiver user id", min_value=0, value=0, key="create_appt_cuid"
        )
        mid = st.number_input(
            "Member user id", min_value=0, value=0, key="create_appt_mid"
        )
        adate = st.date_input(
            "Appointment Date", value=date.today(), key="create_appt_date"
        )
        atime = st.text_input(
            "Appointment Time (HH:MM)",
            value="",
            key="create_appt_time",
        )
        hours = st.number_input(
            "Work hours", value=0.0, format="%f", key="create_appt_hours"
        )
        st.write("Status:")
        col1, col2, col3 = st.columns(3)
        status_val = None
        if col1.button("Confirm", key="create_appt_status_confirm"):
            status_val = "confirm"
        if col2.button("Pending", key="create_appt_status_pending"):
            status_val = "pending"
        if col3.button("Cancel", key="create_appt_status_cancel"):
            status_val = "cancel"
        if status_val:
            payload = {
                "caregiver_user_id": int(cuid),
                "member_user_id": int(mid),
                "appointment_date": adate.isoformat() if adate else None,
                "appointment_time": atime or None,
                "work_hours": float(hours) if hours else None,
                "status": status_val,
            }
            s, r = api_post(BASE_URL, "/appointments/", payload)
            if s in (200, 201):
                st.success(f"Appointment created with status '{status_val}'")
                st.json(r.json())
            else:
                st.error(f"{s}: {r}")

    with st.expander("Update appointment"):
        aid = st.number_input(
            "Appointment ID to update", min_value=1, value=1, key="update_appt_id"
        )
        cuid = st.number_input(
            "Caregiver user id", min_value=0, value=0, key="update_appt_cuid"
        )
        mid = st.number_input(
            "Member user id", min_value=0, value=0, key="update_appt_mid"
        )
        adate = st.date_input(
            "Appointment Date", value=date.today(), key="update_appt_date"
        )
        atime = st.text_input(
            "Appointment Time (HH:MM, optional)",
            value="",
            key="update_appt_time",
        )
        hours = st.number_input(
            "Work hours", value=0.0, format="%f", key="update_appt_hours"
        )
        st.write("Status:")
        col1, col2, col3 = st.columns(3)
        status_val = None
        if col1.button("Confirm", key="update_appt_status_confirm"):
            status_val = "confirm"
        if col2.button("Pending", key="update_appt_status_pending"):
            status_val = "pending"
        if col3.button("Cancel", key="update_appt_status_cancel"):
            status_val = "cancel"
        if status_val:
            payload = {
                "caregiver_user_id": int(cuid),
                "member_user_id": int(mid),
                "appointment_date": adate.isoformat() if adate else None,
                "appointment_time": atime or None,
                "work_hours": float(hours) if hours else None,
                "status": status_val,
            }
            s, r = api_put(BASE_URL, f"/appointments/{aid}", payload)
            if s == 200:
                st.success(f"Appointment updated with status '{status_val}'")
                st.json(r.json())
            else:
                st.error(f"{s}: {r}")

    with st.expander("Delete appointment"):
        aid = st.number_input(
            "Appointment ID to delete", min_value=1, value=1, key="delete_appt_id"
        )
        if st.button("Delete appointment"):
            s, r = api_delete(BASE_URL, f"/appointments/{aid}")
            if s == 204:
                st.success("✅ Appointment deleted successfully!")
            elif s == 200:
                st.success("✅ Appointment deleted successfully!")
                try:
                    st.json(r.json())
                except Exception:
                    pass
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
        mid = st.number_input(
            "Member user id", min_value=1, value=11, key="create_addr_mid"
        )
        street = st.text_input("Street", key="create_addr_street")
        house = st.text_input("House number", key="create_addr_house")
        town = st.text_input("Town", key="create_addr_town")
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

    with st.expander("Update address"):
        mid = st.number_input(
            "Member user id to update", min_value=1, value=11, key="update_addr_mid"
        )
        street = st.text_input("Street (optional)", key="update_addr_street")
        house = st.text_input("House number (optional)", key="update_addr_house")
        town = st.text_input("Town (optional)", key="update_addr_town")
        if st.button("Update address"):
            payload = {}
            # Include street, house_number, town - can be empty string or None
            payload["street"] = street if street else None
            payload["house_number"] = house if house else None
            payload["town"] = town if town else None
            s, r = api_put(BASE_URL, f"/addresses/{mid}", payload)
            if s == 200:
                st.success("✅ Address updated successfully!")
                st.json(r.json())
            else:
                st.error(f"{s}: {r}")

    with st.expander("Delete address"):
        mid = st.number_input(
            "Member user id to delete", min_value=1, value=11, key="delete_addr_mid"
        )
        if st.button("Delete address"):
            s, r = api_delete(BASE_URL, f"/addresses/{mid}")
            if s == 204:
                st.success("✅ Address deleted successfully!")
            elif s == 200:
                st.success("✅ Address deleted successfully!")
                try:
                    st.json(r.json())
                except Exception:
                    pass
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
        email = st.text_input("Email", key="create_user_email")
        given = st.text_input("Given name", key="create_user_given")
        sur = st.text_input("Surname", key="create_user_sur")
        city = st.text_input("City (required)", key="create_user_city")
        phone = st.text_input("Phone number (required)", key="create_user_phone")
        profile_desc = st.text_area("Profile description", key="create_user_desc")
        pwd = st.text_input("Password", type="password", key="create_user_pwd")
        if st.button("Create user"):
            # Only send required and optional fields, do NOT send user_id
            if not (email and given and sur and city and phone and pwd):
                st.error(
                    "All required fields must be filled: email, given name, surname, city, phone number, password."
                )
            else:
                payload = {
                    "email": email,
                    "given_name": given,
                    "surname": sur,
                    "city": city,
                    "phone_number": phone,
                    "profile_description": profile_desc or None,
                    "password": pwd,
                }
                s, r = api_post(BASE_URL, "/users/", payload)
                if s in (200, 201):
                    st.success("User created")
                    st.json(r.json())
                else:
                    st.error(f"{s}: {r}")

    with st.expander("Update user"):
        uid = st.number_input(
            "User ID to update", min_value=1, value=1, key="update_user_id"
        )
        email = st.text_input("Email (optional)", key="update_user_email")
        given = st.text_input("Given name (optional)", key="update_user_given")
        sur = st.text_input("Surname (optional)", key="update_user_sur")
        city = st.text_input("City (optional)", key="update_user_city")
        phone = st.text_input("Phone number (optional)", key="update_user_phone")
        profile_desc = st.text_area(
            "Profile description (optional)", key="update_user_desc"
        )
        if st.button("Update user"):
            payload = {}
            if email:
                payload["email"] = email
            if given:
                payload["given_name"] = given
            if sur:
                payload["surname"] = sur
            if city:
                payload["city"] = city
            if phone:
                payload["phone_number"] = phone
            if profile_desc:
                payload["profile_description"] = profile_desc
            s, r = api_put(BASE_URL, f"/users/{uid}", payload)
            if s == 200:
                st.success("User updated")
                st.json(r.json())
            else:
                st.error(f"{s}: {r}")

    with st.expander("Delete user"):
        uid = st.number_input(
            "User ID to delete", min_value=1, value=1, key="delete_user_id"
        )
        if st.button("Delete user"):
            s, r = api_delete(BASE_URL, f"/users/{uid}")
            if s == 204:
                st.success("✅ User deleted successfully!")
            elif s == 200:
                st.success("✅ User deleted successfully!")
                try:
                    st.json(r.json())
                except Exception:
                    pass
            else:
                st.error(f"{s}: {r}")

# close the centered card container
st.markdown("</div>", unsafe_allow_html=True)
