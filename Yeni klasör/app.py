import streamlit as st
import sqlite3

# 1. DATABASE OPERATIONS
def init_db():
    """Creates the database and the necessary tables if they do not exist."""
    conn = sqlite3.connect("linkedin_drafts.db")
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS drafts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            content TEXT NOT NULL,
            category TEXT,
            status TEXT DEFAULT 'Draft'
        )
    """)
    conn.commit()
    conn.close()

def add_draft(title, content, category):
    """Inserts a new draft into the database."""
    conn = sqlite3.connect("linkedin_drafts.db")
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO drafts (title, content, category) VALUES (?, ?, ?)",
        (title, content, category)
    )
    conn.commit()
    conn.close()

def get_drafts(status_filter):
    """Lists drafts based on their status (Draft/Published)."""
    conn = sqlite3.connect("linkedin_drafts.db")
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id, title, content, category, status FROM drafts WHERE status = ? ORDER BY id DESC",
        (status_filter,)
    )
    rows = cursor.fetchall()
    conn.close()
    return rows

def update_status(draft_id, new_status):
    """Updates the status of a draft."""
    conn = sqlite3.connect("linkedin_drafts.db")
    cursor = conn.cursor()
    cursor.execute("UPDATE drafts SET status = ? WHERE id = ?", (new_status, draft_id))
    conn.commit()
    conn.close()

def delete_draft(draft_id):
    """Deletes a draft permanently from the database."""
    conn = sqlite3.connect("linkedin_drafts.db")
    cursor = conn.cursor()
    cursor.execute("DELETE FROM drafts WHERE id = ?", (draft_id,))
    conn.commit()
    conn.close()

# Initialize the database on startup
init_db()

# 2. STREAMLIT INTERFACE
st.set_page_config(page_title="LinkedIn Planner", layout="wide")

# Title Section
st.title("LinkedIn Post Planner & Draft Tool")
st.write("Step 1 of our project! Write your drafts, track your character limit, and manage your posts.")
st.markdown("---")

# Two-Column Layout
col1, col2 = st.columns([1, 1.2])

# LEFT COLUMN: Create New Post Form
with col1:
    st.subheader("Create New Draft")
    
    title = st.text_input("Post Title (For Internal Tracking)", placeholder="e.g., Python Automation Project Intro")
    
    # Categories translated to English
    categories = [
        "Software & Technology", 
        "Career & Entrepreneurship", 
        "Personal Development", 
        "Daily & Motivation", 
        "Automation & Productivity", 
        "Bugs & Solutions", 
        "Career & Internship Diaries", 
        "Industry Trends & AI", 
        "Resource & Book Recommendations"
    ]
    category = st.selectbox("Category", categories)
    
    content = st.text_area("Post Content", placeholder="Write your LinkedIn post here...", height=250)
    
    # Character Counter & LinkedIn Limit Warnings
    char_count = len(content)
    max_chars = 3000
    remaining = max_chars - char_count
    
    if char_count > 0:
        if remaining >= 0:
            st.info(f"Character Count: {char_count} / {max_chars} ({remaining} remaining)")
        else:
            st.warning(f"Character Limit Exceeded! {abs(remaining)} characters over the limit.")
            
    submit_btn = st.button("Save Draft", use_container_width=True)
    
    if submit_btn:
        if title.strip() == "" or content.strip() == "":
            st.error("Please do not leave the title and content fields empty!")
        else:
            add_draft(title, content, category)
            st.success("Your draft has been successfully saved to the database!")
            st.rerun()

# RIGHT COLUMN: Draft List & Management
with col2:
    st.subheader("My Post Archive")
    
    # Using Tabs to separate Drafts and Published posts
    tab_drafts, tab_published = st.tabs(["Drafts", "Published"])
    
    # TAB 1: Drafts
    with tab_drafts:
        draft_list = get_drafts("Draft")
        if not draft_list:
            st.write("You don't have any active drafts saved yet.")
        else:
            for item in draft_list:
                item_id, item_title, item_content, item_category, item_status = item
                with st.expander(f"📌 {item_title} ({item_category})"):
                    st.text(item_content)
                    
                    # Action buttons aligned in columns
                    btn_col1, btn_col2 = st.columns(2)
                    with btn_col1:
                        if st.button("Mark as Published", key=f"pub_{item_id}", use_container_width=True):
                            update_status(item_id, "Published")
                            st.success("Status updated!")
                            st.rerun()
                    with btn_col2:
                        if st.button("Delete", key=f"del_{item_id}", use_container_width=True):
                            delete_draft(item_id)
                            st.warning("Draft deleted!")
                            st.rerun()

    # TAB 2: Published Posts
    with tab_published:
        published_list = get_drafts("Published")
        if not published_list:
            st.write("You haven't published any posts yet.")
        else:
            for item in published_list:
                item_id, item_title, item_content, item_category, item_status = item
                with st.expander(f"✨ {item_title} ({item_category})"):
                    st.text(item_content)
                    if st.button("↩ Revert to Draft", key=f"rev_{item_id}", use_container_width=True):
                        update_status(item_id, "Draft")
                        st.info("Post reverted back to drafts.")
                        st.rerun()