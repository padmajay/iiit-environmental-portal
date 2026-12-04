import csv
import os
import streamlit as st
from streamlit_paste_button import paste_image_button

CSV_FILE = "complaints.csv"

def initialize_csv():
    if not os.path.exists(CSV_FILE):
        with open(CSV_FILE, mode="w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(
                [
                    "ID",
                    "Name",
                    "Contact",
                    "Pollution",
                    "Incident_Score",
                    "Impact_Score",
                    "People_Score",
                    "Duration_Score",
                    "Frequency_Score",
                    "Total_Score",
                    "Priority",
                    "Desc_Line1",
                    "Desc_Line2",
                    "Location",
                    "Image",
                    "Status",
                ]
            )


def load_complaints():
    complaints = []
    if os.path.exists(CSV_FILE):
        with open(CSV_FILE, mode="r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                complaints.append(row)
    return complaints


def save_complaints(complaints):
    if not complaints:
        return
    fieldnames = [
        "ID",
        "Name",
        "Contact",
        "Pollution",
        "Incident_Score",
        "Impact_Score",
        "People_Score",
        "Duration_Score",
        "Frequency_Score",
        "Total_Score",
        "Priority",
        "Desc_Line1",
        "Desc_Line2",
        "Location",
        "Image",
        "Status",
    ]
    with open(CSV_FILE, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(complaints)


def generate_unique_id(complaints):
    if not complaints:
        return "ENV-0001"
    last_id_str = complaints[-1]["ID"]
    try:
        num = int(last_id_str.split("-")[1])
        return f"ENV-{num + 1:04d}"
    except (IndexError, ValueError):
        return f"ENV-{len(complaints) + 1:04d}"


def reset_category_assessment():
    # Reset only category-dependent answers; retain other entered details.
    st.session_state.pop("registration_incident", None)
    st.session_state.pop("registration_impact", None)


# --- Streamlit UI Setup ---
initialize_csv()
st.title("🌱 IIIT Environmental Complaint Portal")

# Sidebar for Role and Navigation
user_type = st.sidebar.selectbox("Select User Type", ["Public", "Administrator"])
menu = st.sidebar.radio(
    "Navigation",
    [
        "Register Complaint",
        "View Complaints",
        "Check / Update Status",
        "Constitutional Provisions",
        "Summary Report",
    ],
)

complaints = load_complaints()

# --- 1. Register Complaint ---
if menu == "Register Complaint":
    st.header("Register a New Environmental Complaint")

    # Clipboard image paste component is kept outside the form because it is
    # a custom Streamlit component. The image is retained in session state
    # while the user completes and submits the complaint form.
    st.markdown("### Supporting Image (Optional)")
    st.caption("Copy an image, click the button below, then paste it from your clipboard.")
    paste_result = paste_image_button("📋 Paste image from clipboard", key=f"complaint_image_paste_{st.session_state.get('paste_generation', 0)}")
    if paste_result.image_data is not None:
        # A component may return the same image on subsequent reruns.
        image_signature = (paste_result.image_data.size, paste_result.image_data.mode, paste_result.image_data.tobytes())
        if st.session_state.get("last_paste_signature") != image_signature:
            st.session_state["last_paste_signature"] = image_signature
            st.session_state["pasted_complaint_image"] = paste_result.image_data

    if st.session_state.get("pasted_complaint_image") is not None:
        st.image(st.session_state["pasted_complaint_image"], caption="Image attached to this complaint", width=350)
        if st.button("Remove pasted image", key="remove_complaint_image"):
            st.session_state.pop("pasted_complaint_image", None)
            st.session_state.pop("last_paste_signature", None)
            st.session_state["paste_generation"] = st.session_state.get("paste_generation", 0) + 1
            st.rerun()

    name = st.text_input("Your Name *")
    contact = st.text_input("IIIT Email ID (*@iiit.ac.in) *")

    pollution_type = st.selectbox(
        "Choose Problem Type", ["Air", "Water", "Noise", "Land / waste", "Light"],
        key="registration_pollution", on_change=reset_category_assessment
    )

    st.markdown(f"### Assessment Details for {pollution_type} Pollution")

    # 1. Incident Severity based on pollution type
    if pollution_type == "Air":
        inc_options = {
            "[1] Other incidents (routine dust, minor odour)": 1,
            "[2] Heavy kitchen exhaust, open waste burning, construction dust, vehicle emissions/congestion": 2,
            "[3] Active fire/smoke, LPG/gas leak, toxic fumes/chemical release": 3,
        }
    elif pollution_type == "Water":
        inc_options = {
            "[1] Other incidents (minor leakage, tap overflow, stagnant water)": 1,
            "[2] Grease-trap overflow from mess, turbid construction runoff, high TDS": 2,
            "[3] Contaminated drinking water, sewage overflow, chemical/lab spill, STP discharge": 3,
        }
    elif pollution_type == "Noise":
        inc_options = {
            "[1] Other incidents (crowd noise, routine generators)": 1,
            "[2] Day-time amphitheatre music, construction machinery, exhaust-blower noise": 2,
            "[3] Night-time loud music/DJ, construction without enclosure near hostels, above silence limits": 3,
        }
    elif pollution_type == "Land / waste":
        inc_options = {
            "[1] Other incidents (litter, plastic, minor garbage)": 1,
            "[2] Soil erosion": 2,
            "[3] Hazardous/e-waste dumping, chemical/oil spill on soil, bio-medical waste mismanagement": 3,
        }
    else:  # Light
        inc_options = {
            "[1] Over-lit pathways": 1,
            "[2] Sports floodlights beyond schedule": 2,
            "[3] Event or construction floodlighting": 3,
        }

    selected_inc = st.selectbox(
        "1. Incident Severity", list(inc_options.keys()), key="registration_incident"
    )
    inc_score = inc_options[selected_inc]

    # 2. Impact Level based on pollution type
    if pollution_type == "Air":
        imp_options = {
            "[1] Bad odour, haze, dust deposition": 1,
            "[2] Headache, dizziness, nausea, eye/throat irritation, plant/animal loss": 2,
            "[3] Breathing problem / asthma attack, respiratory/eye infection": 3,
        }
    elif pollution_type == "Water":
        imp_options = {
            "[1] Bad odour, turbidity, colour change": 1,
            "[2] Nausea, stomach upset, skin rash, fish/animal death": 2,
            "[3] Waterborne disease / infection (diarrhoea, typhoid, jaundice)": 3,
        }
    elif pollution_type == "Noise":
        imp_options = {
            "[1] Mild annoyance": 1,
            "[2] Headache, stress, irritation, concentration difficulty": 2,
            "[3] Temporary/permanent hearing damage, severe sleep/class disturbance": 3,
        }
    elif pollution_type == "Land / waste":
        imp_options = {
            "[1] Loss of landscape, bad odour": 1,
            "[2] Loss of vegetation/trees, waterlogging, erosion damage": 2,
            "[3] Disease/infection (vector-borne), soil contamination": 3,
        }
    else:  # Light
        imp_options = {
            "[1] Loss of night sky visibility, energy wastage": 1,
            "[2] Headache, eye strain, disturbed study": 2,
            "[3] Severe sleep disruption, injury/accident from glare, eye damage": 3,
        }

    selected_imp = st.selectbox("2. Impact Level", list(imp_options.keys()), key="registration_impact")
    imp_score = imp_options[selected_imp]

    # 3. People Affected
    peop_options = {
        "[1] Fewer than 10 people": 1,
        "[2] 10 to 100 people": 2,
        "[3] More than 100 people": 3,
    }
    selected_peop = st.selectbox(
        "3. People Affected", list(peop_options.keys())
    )
    peop_score = peop_options[selected_peop]

    # 4. Duration
    dur_options = {"[0] Minutes": 0, "[1] Hours": 1, "[2] Days": 2}
    selected_dur = st.selectbox("4. Duration", list(dur_options.keys()))
    dur_score = dur_options[selected_dur]

    # 5. Frequency
    freq_options = {
        "[0] 2-4 times / just once": 0,
        "[1] More than 5 times (or 3+ times)": 1,
    }
    selected_freq = st.selectbox("5. Frequency", list(freq_options.keys()))
    freq_score = freq_options[selected_freq]

    st.markdown("---")
    desc1 = st.text_input("Description Line 1 (What happened?)")
    desc2 = st.text_input("Description Line 2 (Immediate effect/concern)")
    location = st.text_input("Location and Landmark *")

    submitted = st.button("Submit Complaint", key="submit_complaint")
    if submitted:
        name, contact, location = name.strip(), contact.strip(), location.strip()
        if not name or not contact or not location:
            st.error(
                "❌ Please fill out all mandatory fields (Name, Email, Location)."
            )
        elif not contact.endswith("@iiit.ac.in"):
            st.error("❌ Invalid email! Please use your official @iiit.ac.in email ID.")
        else:
            total_score = (
                inc_score + imp_score + peop_score + dur_score + freq_score
            )
            priority = (
                "HIGH"
                if total_score >= 10
                else "MEDIUM"
                if total_score >= 6
                else "LOW"
            )
            complaint_id = generate_unique_id(complaints)

            # Save the pasted image locally and store its path in the CSV.
            image_path = ""
            pasted_image = st.session_state.get("pasted_complaint_image")
            if pasted_image is not None:
                image_folder = "complaint_images"
                os.makedirs(image_folder, exist_ok=True)
                image_path = os.path.join(image_folder, f"{complaint_id}.png")
                pasted_image.save(image_path, format="PNG")

            new_record = {
                "ID": complaint_id,
                "Name": name,
                "Contact": contact,
                "Pollution": pollution_type,
                "Incident_Score": inc_score,
                "Impact_Score": imp_score,
                "People_Score": peop_score,
                "Duration_Score": dur_score,
                "Frequency_Score": freq_score,
                "Total_Score": total_score,
                "Priority": priority,
                "Desc_Line1": desc1,
                "Desc_Line2": desc2,
                "Location": location,
                "Image": image_path,
                "Status": "Registered",
            }
            complaints.append(new_record)
            save_complaints(complaints)
            st.session_state.pop("pasted_complaint_image", None)
            st.session_state.pop("last_paste_signature", None)
            st.session_state["paste_generation"] = st.session_state.get("paste_generation", 0) + 1
            st.success(
                f"✅ Complaint Registered Successfully! Complaint ID: **{complaint_id}** | Priority Level: **{priority}**"
            )

# --- 2. View Complaints ---
elif menu == "View Complaints":
    st.header("View Complaints by Keyword")
    keyword = st.selectbox(
        "Filter by Pollution Type",
        ["All", "Air", "Water", "Noise", "Land / waste", "Light"],
    )

    filtered = (
        complaints
        if keyword == "All"
        else [c for c in complaints if keyword.lower() in c["Pollution"].lower()]
    )

    if not filtered:
        st.info("No complaints found matching this filter.")
    else:
        for c in filtered:
            with st.expander(
                f"{c['Pollution']} at {c['Location']} ({c['Priority']} Priority)"
            ):
                if user_type == "Administrator":
                    st.write(f"**Complaint ID:** {c['ID']}")
                    st.write(f"**Complainant:** {c['Name']} ({c['Contact']})")
                st.write(f"**Description:** {c['Desc_Line1']} | {c['Desc_Line2']}")
                st.write(f"**Priority Score:** {c['Total_Score']} | **Status:** {c['Status']}")
                image_path = c.get("Image", "")
                if image_path and os.path.isfile(image_path):
                    st.image(image_path, caption="Supporting evidence", width=350)

# --- 3. Check / Update Status ---
elif menu == "Check / Update Status":
    st.header("Complaint Status Management")
    target_id = st.text_input("Enter Complaint ID (e.g., ENV-0001)").strip()

    if target_id:
        found = next(
            (c for c in complaints if c["ID"].lower() == target_id.lower()), None
        )
        if found:
            st.write(f"**Type:** {found['Pollution']}")
            st.write(f"**Location:** {found['Location']}")
            st.write(f"**Priority:** {found['Priority']}")
            st.write(f"**Current Status:** {found['Status']}")
            image_path = found.get("Image", "")
            if image_path and os.path.isfile(image_path):
                st.image(image_path, caption="Supporting evidence", width=350)

            if user_type == "Administrator":
                new_status = st.selectbox(
                    "Select New Status", ["Registered", "In progress", "Resolved"],
                    index=["Registered", "In progress", "Resolved"].index(found["Status"]) if found["Status"] in ["Registered", "In progress", "Resolved"] else 0,
                    key=f"status_{found['ID']}"
                )
                if st.button("Save Status Update"):
                    found["Status"] = new_status
                    save_complaints(complaints)
                    st.success(f"✅ Status updated successfully to '{new_status}'!")
        else:
            st.error(f"❌ Complaint ID '{target_id}' not found.")

# --- 4. Constitutional Provisions ---
elif menu == "Constitutional Provisions":
    st.header("Constitutional Provisions Related to Environmental Protection")
    st.write(
        "The following constitutional provisions explain the relationship "
        "between environmental protection, citizens' rights and public responsibilities."
    )

    provisions = [
        (
            "Article 21 | Right to Life",
            "The Supreme Court has interpreted this right to include the right to live in a clean, healthy and pollution-free environment."
        ),
        (
            "Article 14 | Equality before Law",
            "Environmental decisions and actions by public authorities must not be arbitrary or unfair; it can support challenges to unequal or arbitrary environmental harm."
        ),
        (
            "Article 19(1)(a) | Freedom of Speech and Expression",
            "People can raise awareness, share information and express concerns about environmental pollution, subject to reasonable legal restrictions."
        ),
        (
            "Article 32 | Constitutional Remedies in Supreme Court",
            "A person may approach the Supreme Court to enforce Fundamental Rights, including Article 21, in appropriate environmental cases."
        ),
        (
            "Article 226 | High Court Writ Powers",
            "High Courts can issue writs to protect Fundamental Rights and for other legal purposes, including appropriate environmental matters."
        ),
        (
            "Article 47 | Public Health",
            "The State must treat improvement of public health as a primary duty; pollution control supports this duty."
        ),
        (
            "Article 48A | Environmental Protection",
            "The State should protect and improve the environment and safeguard forests and wildlife."
        ),
        (
            "Article 51A(g) | Citizen's Environmental Duty",
            "Every citizen has a duty to protect and improve nature, including forests, lakes, rivers and wildlife, and show compassion for living creatures."
        ),
        (
            "Article 243G read with Eleventh Schedule | Panchayat Functions",
            "State laws may give Panchayats responsibilities for matters such as social forestry, minor forest produce and water management."
        ),
        (
            "Article 243W read with Twelfth Schedule | Municipal Functions",
            "State laws may give municipalities responsibilities relating to public health, sanitation, solid waste management, urban forestry and environmental protection."
        ),
    ]

    for title, description in provisions:
        st.markdown(f"**{title}**")
        st.write(description)
        st.markdown("---")

    st.subheader("IMPORTANT NOTE")
    st.markdown(
        """
        - Article 21, Article 48A and Article 51A(g) are the principal constitutional provisions commonly cited for environmental protection.
        - Articles 14, 19(1)(a), 32 and 226 support environmental rights or remedies in relevant cases.
        - Articles 47, 243G and 243W provide related public-health or local-governance support.
        - These are constitutional provisions. Detailed pollution-control rules and enforcement are mainly provided by laws such as the Environment (Protection) Act, 1986; Water (Prevention and Control of Pollution) Act, 1974; and Air (Prevention and Control of Pollution) Act, 1981.
        - This file is a simplified educational summary, not legal advice.
        """
    )

# --- 5. Summary Report ---
elif menu == "Summary Report":
    st.header("Overall Pollution Summary Report")
    if not complaints:
        st.info("No complaints recorded yet.")
    else:
        summary = {}
        for c in complaints:
            ptype = c["Pollution"]
            prio = c["Priority"]
            if ptype not in summary:
                summary[ptype] = {"HIGH": 0, "MEDIUM": 0, "LOW": 0, "Total": 0}
            summary[ptype][prio] += 1
            summary[ptype]["Total"] += 1

        st.table(summary)