import streamlit as st
from openai import OpenAI

# Page setup
st.set_page_config(page_title="Social Media Account Setup Assistant", layout="wide")

st.title("Social Media Account Setup Assistant")
st.write("Enter your profile details once, generate custom bios with AI, and open each platform to copy and paste your info.")

# Default 15 social media platforms and their sign-up / home URLs
DEFAULT_PLATFORMS = {
    "Blue Sky": "https://bsky.app/",
    "Facebook": "https://www.facebook.com/r.php",
    "Gab": "https://gab.com/auth/sign_up",
    "Gettr": "https://gettr.com/onboarding",
    "Instagram": "https://www.instagram.com/accounts/emailsignup/",
    "Patreon": "https://www.patreon.com/signup",
    "Pinterest": "https://www.pinterest.com/",
    "Rumble": "https://rumble.com/register.php",
    "SoundCloud": "https://soundcloud.com/",
    "Substack": "https://substack.com/signup",
    "Threads": "https://www.threads.net/",
    "Tik Tok": "https://www.tiktok.com/signup",
    "Truth Social": "https://truthsocial.com/",
    "X (formerly known as Twitter)": "https://x.com/i/flow/signup",
    "YouTube": "https://www.youtube.com/"
}

# Store platforms and generated bios in session state so they stay saved while you use the app
if "platforms" not in st.session_state:
    st.session_state.platforms = DEFAULT_PLATFORMS.copy()

if "generated_bios" not in st.session_state:
    st.session_state.generated_bios = {}

if "completed_platforms" not in st.session_state:
    st.session_state.completed_platforms = set()

# Sidebar for API key and adding custom platforms (URLs)
with st.sidebar:
    st.header("1. API Settings")
    # Tries to load from Streamlit Secrets first, otherwise lets user type it in
    default_key = st.secrets.get("OPENAI_API_KEY", "") if hasattr(st, "secrets") else ""
    openai_api_key = st.text_input("OpenAI API Key", value=default_key, type="password")
    
    st.divider()
    st.header("2. Add More Platforms")
    st.write("Add extra websites or social networks to your checklist.")
    new_platform_name = st.text_input("Platform Name (e.g., LinkedIn)")
    new_platform_url = st.text_input("Sign-Up URL (e.g., https://www.linkedin.com/signup)")
    
    if st.button("Add Platform to List"):
        if new_platform_name.strip() and new_platform_url.strip():
            clean_url = new_platform_url.strip()
            if not clean_url.startswith(("http://", "https://")):
                clean_url = "https://" + clean_url
            st.session_state.platforms[new_platform_name.strip()] = clean_url
            st.success(f"Added {new_platform_name.strip()}!")
        else:
            st.warning("Please enter both a name and a URL.")

# Main Area: Session-Stored Profile Information
st.header("Step 1: Your Profile Information")
col1, col2 = st.columns([2, 1])

with col1:
    display_name = st.text_input("Display Name / Brand Name", placeholder="Jane Doe")
    username = st.text_input("Preferred Username / Handle", placeholder="janedoe_official")
    email = st.text_input("Sign-Up Email Address", placeholder="jane@example.com")
    base_bio = st.text_area(
        "About You / Main Bio Idea",
        placeholder="I share daily tips on cooking, gardening, and simple living.",
        height=100
    )
    website_link = st.text_input("Your Website or Link-in-Bio URL", placeholder="https://example.com")

with col2:
    st.write("Profile Image")
    uploaded_image = st.file_uploader("Upload Profile Picture", type=["png", "jpg", "jpeg"])
    if uploaded_image is not None:
        st.image(uploaded_image, caption="Your Profile Photo", width=180)
        st.download_button(
            label="Download Ready-to-Upload Copy",
            data=uploaded_image.getvalue(),
            file_name=f"profile_pic_{uploaded_image.name}",
            mime=uploaded_image.type
        )

st.divider()

# Step 2: Select Platforms and Generate AI Bios
st.header("Step 2: Choose Platforms & Tailor Your Bios")

all_platform_names = list(st.session_state.platforms.keys())
selected_platforms = st.multiselect(
    "Select the platforms you want to set up right now:",
    options=all_platform_names,
    default=all_platform_names
)

tone = st.selectbox(
    "Choose the tone for your AI-written bios:",
    ["Friendly & Casual", "Professional & Polished", "Short & Punchy", "Funny & Creative"]
)

if st.button("Generate Custom Bios for Selected Platforms", type="primary"):
    if not openai_api_key:
        st.error("Please enter your OpenAI API key in the left sidebar first.")
    elif not base_bio.strip():
        st.warning("Please write a short 'About You' description in Step 1 so the AI knows what to write about.")
    elif not selected_platforms:
        st.warning("Please select at least one platform from the dropdown box.")
    else:
        client = OpenAI(api_key=openai_api_key)
        with st.spinner("Writing custom bios tailored for each platform..."):
            for platform in selected_platforms:
                prompt = (
                    f"Write a social media bio for {platform}. "
                    f"Name: {display_name}. "
                    f"Details: {base_bio}. "
                    f"Tone: {tone}. "
                    f"Keep it strictly within {platform}'s character limit and format rules. "
                    f"Return only the bio text with no quotes or extra explanation."
                )
                try:
                    response = client.chat.completions.create(
                        model="gpt-4o-mini",
                        messages=[{"role": "user", "content": prompt}],
                        max_tokens=150
                    )
                    st.session_state.generated_bios[platform] = response.choices[0].message.content.strip()
                except Exception as e:
                    st.error(f"Error generating bio for {platform}: {e}")
                    break

st.divider()

# Step 3: Copy-and-Paste Launchpad
st.header("Step 3: Copy & Paste Launchpad")
st.write("Click the link to open each sign-up page, then use the copy icons on the right side of each box to paste your details.")

if not selected_platforms:
    st.info("Select platforms in Step 2 to see your setup cards here.")
else:
    # Progress tracker
    done_count = sum(1 for p in selected_platforms if p in st.session_state.completed_platforms)
    st.progress(done_count / len(selected_platforms), text=f"Completed {done_count} of {len(selected_platforms)} selected platforms")

    for platform in selected_platforms:
        url = st.session_state.platforms[platform]
        is_done = platform in st.session_state.completed_platforms
        
        with st.expander(f"{'✅' if is_done else '⬜'} {platform}", expanded=not is_done):
            c1, c2 = st.columns([1, 2])
            with c1:
                st.link_button(f"Open {platform} Sign-Up Page ↗", url, use_container_width=True)
                checked = st.checkbox("Mark account as created", value=is_done, key=f"chk_{platform}")
                if checked:
                    st.session_state.completed_platforms.add(platform)
                else:
                    st.session_state.completed_platforms.discard(platform)
            
            with c2:
                if display_name:
                    st.caption("Display Name (click copy icon on right):")
                    st.code(display_name, language=None)
                if username:
                    st.caption("Username (click copy icon on right):")
                    st.code(username, language=None)
                if email:
                    st.caption("Email (click copy icon on right):")
                    st.code(email, language=None)
                
                bio_to_show = st.session_state.generated_bios.get(platform, base_bio)
                if bio_to_show:
                    st.caption(f"Bio for {platform} (click copy icon on right):")
                    st.code(bio_to_show, language=None)
                if website_link:
                    st.caption("Website Link (click copy icon on right):")
                    st.code(website_link, language=None)
