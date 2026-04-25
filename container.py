import streamlit as st
import json
import os
import re

DATA_FILE = "sites.json"

# -------------------- DATA FUNCTIONS --------------------
def load_sites():
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r") as f:
                return json.load(f)
        except Exception:
            return []
    return []

def save_sites(sites):
    with open(DATA_FILE, "w") as f:
        json.dump(sites, f, indent=4)

def normalize_url(url: str) -> str:
    """Ensure URL has a scheme so iframe and links work correctly."""
    url = url.strip()
    if url and not re.match(r"^https?://", url, re.IGNORECASE):
        url = "https://" + url
    return url

# -------------------- INIT --------------------
# FIX 1: Store sites in session_state so data survives reruns
if "sites" not in st.session_state:
    st.session_state.sites = load_sites()

# FIX 2: Default open_url to None so iframe section is hidden at start
if "open_url" not in st.session_state:
    st.session_state.open_url = None

st.set_page_config(page_title="Website Container", page_icon="🌐")

# -------------------- STYLE --------------------
st.markdown("""
<style>
body { background-color: #0e1117; }
.card {
    padding: 15px;
    border-radius: 12px;
    background-color: #1c1f26;
    border: 1px solid #2a2d35;
    margin-bottom: 10px;
}
</style>
""", unsafe_allow_html=True)

# -------------------- TITLE --------------------
st.title("🌐 Website Container")

# -------------------- ADD WEBSITE --------------------
st.subheader("➕ Add Website")

# FIX 3: Use distinct variable names — not col1/col2 reused later
add_col1, add_col2 = st.columns(2)

with add_col1:
    name = st.text_input("Website Name")

with add_col2:
    url = st.text_input("Website URL", placeholder="e.g. google.com or https://google.com")

if st.button("Add"):
    if name.strip() and url.strip():
        clean_url = normalize_url(url)                         # FIX 4: normalize before saving
        st.session_state.sites.append({"name": name.strip(), "url": clean_url})
        save_sites(st.session_state.sites)
        st.success(f"'{name}' added!")
        st.rerun()
    else:
        st.warning("Please fill both fields.")

# -------------------- DISPLAY --------------------
st.subheader("📂 Your Websites")

if not st.session_state.sites:
    st.info("No websites added yet.")

# FIX 5: Iterate by index range — safe for deletions mid-loop
for i in range(len(st.session_state.sites)):
    if i >= len(st.session_state.sites):
        break

    site = st.session_state.sites[i]

    st.markdown('<div class="card">', unsafe_allow_html=True)

    # FIX 6: Unique column variable names per card row
    name_col, open_col, del_col = st.columns([4, 1, 1])

    with name_col:
        st.write(f"🔗 **{site['name']}**")
        st.caption(site["url"])

    with open_col:
        if st.button("Open", key=f"open_{i}"):
            # FIX 7: Toggle — clicking Open again on the same site closes preview
            if st.session_state.open_url == site["url"]:
                st.session_state.open_url = None
            else:
                st.session_state.open_url = site["url"]
            st.rerun()

    with del_col:
        if st.button("❌", key=f"delete_{i}"):
            # FIX 8: Clear preview if the deleted site was being shown
            if st.session_state.open_url == site["url"]:
                st.session_state.open_url = None
            st.session_state.sites.pop(i)        # FIX 9: modify session_state, not stale local var
            save_sites(st.session_state.sites)
            st.rerun()

    st.markdown(f'<a href="{site["url"]}" target="_blank">↗ Open in Browser</a>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

# -------------------- IFRAME VIEW --------------------
if st.session_state.open_url:
    st.divider()
    st.subheader("🌍 Preview")

    # FIX 10: Provide a way to close the preview
    if st.button("✕ Close Preview"):
        st.session_state.open_url = None
        st.rerun()

    st.info(
        "Some websites block embedding. If the preview is blank, use **Open in Browser** instead.",
        icon="ℹ️",
    )
    st.components.v1.iframe(st.session_state.open_url, height=500, scrolling=True)
