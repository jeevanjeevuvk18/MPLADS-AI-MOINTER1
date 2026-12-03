"""
Karnataka MPLADS - Supabase Backend
Authentication, profiles, progress, feedback and evidence storage.
"""

import os
import re
import uuid
from datetime import datetime, timezone
from pathlib import PurePosixPath

import streamlit as st
from supabase import create_client


BUCKET_NAME = "project-evidence"


def get_supabase_client():
    """Create a Supabase client using Streamlit secrets."""
    try:
        url = st.secrets["SUPABASE_URL"]
        key = st.secrets["SUPABASE_ANON_KEY"]
    except Exception as exc:
        raise RuntimeError(
            "Supabase credentials are missing. "
            "Add SUPABASE_URL and SUPABASE_ANON_KEY "
            "in Streamlit Cloud → Settings → Secrets."
        ) from exc

    if not url or not key:
        raise RuntimeError("Supabase URL or public key is empty.")

    return create_client(url, key)


def get_client():
    """Get the authenticated client from the current session."""
    client = st.session_state.get("mplads_supabase")

    if client is None:
        raise RuntimeError("Please sign in to the MPLADS portal.")

    return client


def get_current_user():
    """Return the current portal user."""
    user = st.session_state.get("mplads_user")

    if not user:
        raise RuntimeError("You are not signed in.")

    return user


# --------------------------------------------------
# 1. SIGN IN
# --------------------------------------------------

def sign_in(email, password):
    if not email or not password:
        raise ValueError("Enter your email address and password.")

    client = get_supabase_client()

    try:
        response = client.auth.sign_in_with_password({
            "email": email.strip(),
            "password": password
        })

        auth_user = response.user

        if not auth_user:
            raise RuntimeError("Supabase did not return a user account.")

        result = (
            client.table("profiles")
            .select("id, full_name, role, is_active")
            .eq("id", str(auth_user.id))
            .limit(1)
            .execute()
        )

        if not result.data:
            client.auth.sign_out()
            raise PermissionError(
                "Your account has no portal profile. "
                "Contact the administrator."
            )

        profile = result.data[0]

        if not profile.get("is_active", False):
            client.auth.sign_out()
            raise PermissionError("Your portal account is inactive.")

        role = str(profile.get("role", "")).lower()

        if role not in ("admin", "officer"):
            client.auth.sign_out()
            raise PermissionError("Your portal role is not authorised.")

        user_profile = {
            "id": str(auth_user.id),
            "email": auth_user.email or email,
            "full_name": profile.get("full_name", "Portal User"),
            "role": role,
            "is_active": True
        }

        return client, user_profile

    except Exception:
        raise


# --------------------------------------------------
# 2. SIGN OUT
# --------------------------------------------------

def sign_out():
    client = st.session_state.get("mplads_supabase")

    try:
        if client:
            client.auth.sign_out()
    finally:
        st.session_state.pop("mplads_supabase", None)
        st.session_state.pop("mplads_user", None)


# --------------------------------------------------
# 3. SAVE PROJECT PROGRESS
# --------------------------------------------------

def save_progress(
    project_id,
    project_name,
    progress_percent,
    status,
    notes,
    user_id,
    evidence_paths=None
):
    client = get_client()
    current_user = get_current_user()

    if str(user_id) != str(current_user["id"]):
        raise PermissionError("You cannot submit updates for another user.")

    progress = max(0, min(100, float(progress_percent)))

    paths = evidence_paths or []

    before_path = paths[0] if len(paths) > 0 else None
    after_path = paths[1] if len(paths) > 1 else None

    combined_notes = (
        f"Status: {status}\n"
        f"Progress note: {notes or ''}"
    )

    record = {
        "user_id": str(user_id),
        "project_id": str(project_id),
        "project_name": str(project_name),
        "progress_percent": progress,
        "notes": combined_notes,
        "before_image_path": before_path,
        "after_image_path": after_path
    }

    response = (
        client.table("project_updates")
        .insert(record)
        .execute()
    )

    return response.data


# --------------------------------------------------
# 4. LIST PROJECT PROGRESS
# --------------------------------------------------

def list_progress(user_id=None):
    client = get_client()
    current_user = get_current_user()

    query = (
        client.table("project_updates")
        .select("*")
        .order("created_at", desc=True)
    )

    if current_user.get("role") != "admin":
        query = query.eq("user_id", current_user["id"])
    elif user_id:
        query = query.eq("user_id", user_id)

    response = query.execute()

    return response.data or []


# --------------------------------------------------
# 5. SAVE CITIZEN FEEDBACK
# --------------------------------------------------

def save_feedback(project_ref, category, message, name):
    client = get_client()
    current_user = get_current_user()

    if not message or not str(message).strip():
        raise ValueError("Please enter your feedback.")

    feedback_message = (
        f"Category: {category}\n"
        f"Project reference: {project_ref or 'Not provided'}\n"
        f"Feedback: {message.strip()}"
    )

    record = {
        "user_id": current_user["id"],
        "name": name or "Anonymous",
        "email": current_user.get("email", ""),
        "constituency": project_ref or "",
        "message": feedback_message
    }

    response = (
        client.table("citizen_feedback")
        .insert(record)
        .execute()
    )

    return response.data


# --------------------------------------------------
# 6. LIST CITIZEN FEEDBACK
# --------------------------------------------------

def list_feedback():
    client = get_client()
    current_user = get_current_user()

    if current_user.get("role") != "admin":
        raise PermissionError("Administrator access required.")

    response = (
        client.table("citizen_feedback")
        .select("*")
        .order("created_at", desc=True)
        .execute()
    )

    return response.data or []


# --------------------------------------------------
# 7. LIST PORTAL USERS
# --------------------------------------------------

def list_profiles():
    client = get_client()
    current_user = get_current_user()

    if current_user.get("role") != "admin":
        raise PermissionError("Administrator access required.")

    response = (
        client.table("profiles")
        .select("id, full_name, role, is_active, created_at")
        .order("created_at", desc=True)
        .execute()
    )

    return response.data or []


# --------------------------------------------------
# 8. ACTIVATE / DEACTIVATE USERS
# --------------------------------------------------

def set_user_active(user_id, active):
    client = get_client()
    current_user = get_current_user()

    if current_user.get("role") != "admin":
        raise PermissionError("Administrator access required.")

    if str(user_id) == str(current_user["id"]) and not active:
        raise ValueError("You cannot deactivate your own account here.")

    response = (
        client.table("profiles")
        .update({"is_active": bool(active)})
        .eq("id", str(user_id))
        .execute()
    )

    return response.data


# --------------------------------------------------
# 9. UPLOAD PROJECT EVIDENCE PHOTOGRAPHS
# --------------------------------------------------

def upload_evidence(file, project_id, user_id, image_type):
    client = get_client()
    current_user = get_current_user()

    if str(user_id) != str(current_user["id"]):
        raise PermissionError("You cannot upload for another user.")

    if image_type not in ("before", "after"):
        raise ValueError("Image type must be before or after.")

    if file is None:
        raise ValueError("No image was selected.")

    original_name = getattr(file, "name", "evidence.jpg")
    extension = PurePosixPath(original_name).suffix.lower()

    allowed = (".jpg", ".jpeg", ".png")

    if extension not in allowed:
        raise ValueError("Only JPG, JPEG and PNG images are allowed.")

    safe_project = re.sub(
        r"[^a-zA-Z0-9_-]",
        "_",
        str(project_id)
    )[:60]

    timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S")
    unique_name = uuid.uuid4().hex[:10]

    file_path = (
        f"{user_id}/{safe_project}/"
        f"{timestamp}_{image_type}_{unique_name}{extension}"
    )

    file_bytes = file.getvalue()

    if not file_bytes:
        raise ValueError("The selected image is empty.")

    if len(file_bytes) > 10 * 1024 * 1024:
        raise ValueError("Image size must be below 10 MB.")

    content_types = {
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".png": "image/png"
    }

    client.storage.from_(BUCKET_NAME).upload(
        path=file_path,
        file=file_bytes,
        file_options={
            "content-type": content_types[extension],
            "upsert": "false"
        }
    )

    return file_path
