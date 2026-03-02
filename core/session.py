from __future__ import annotations

from enum import Enum

import streamlit as st


class SessionKey(str, Enum):
    MESSAGES = "messages"
    PERSONA = "persona"
    PERSONA_PROFILE = "persona_profile"
    HANDOFF_CONTEXT = "handoff_context"
    ESCALATIONS = "escalations"
    ESCALATION_COUNTER = "escalation_counter"


def init_session_state() -> None:
    if SessionKey.MESSAGES.value not in st.session_state:
        st.session_state[SessionKey.MESSAGES.value] = []
    if SessionKey.PERSONA.value not in st.session_state:
        st.session_state[SessionKey.PERSONA.value] = None
    if SessionKey.PERSONA_PROFILE.value not in st.session_state:
        st.session_state[SessionKey.PERSONA_PROFILE.value] = None
    if SessionKey.HANDOFF_CONTEXT.value not in st.session_state:
        st.session_state[SessionKey.HANDOFF_CONTEXT.value] = None
    if SessionKey.ESCALATIONS.value not in st.session_state:
        st.session_state[SessionKey.ESCALATIONS.value] = []
    if SessionKey.ESCALATION_COUNTER.value not in st.session_state:
        st.session_state[SessionKey.ESCALATION_COUNTER.value] = 0
