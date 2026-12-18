
def initialize_session(session_state):
    """Initialize authentication session variables."""

    if "logged_in" not in session_state:
        session_state["logged_in"] = False

    if "user" not in session_state:
        session_state["user"] = None


def start_session(session_state, user):
    """Start a user session after successful login."""

    session_state["logged_in"] = True
    session_state["user"] = user


def logout_user(session_state):
    """End the current user session."""

    session_state["logged_in"] = False
    session_state["user"] = None
