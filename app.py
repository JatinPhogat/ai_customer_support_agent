from __future__ import annotations

import streamlit as st

from core.escalation import build_handoff_context, should_escalate
from core.kb import load_kb, retrieve_kb_snippet
from core.llm import detect_persona_profile, generate_response, get_groq_client
from core.persona import classify_persona
from core.session import SessionKey, init_session_state
from core.types import ChatMessage, PersonaProfile
from config import get_settings


def main() -> None:
    settings = get_settings()

    st.set_page_config(page_title=settings.app_name, page_icon="💬", layout="centered")
    st.title(settings.app_name)

    init_session_state()

    kb = load_kb()
    client = get_groq_client()

    # Custom chat-like layout styling
    st.markdown(
        """
        <style>
        .chat-row {margin: 0.35rem 0;}
        .chat-bubble {
            display: inline-block;
            padding: 0.6rem 0.9rem;
            border-radius: 16px;
            max-width: 95%;
            word-wrap: break-word;
            font-size: 0.95rem;
        }
        .chat-bubble-user {
            background-color: #25d366;
            color: #000000;
        }
        .chat-bubble-bot {
            background-color: #2a2f32;
            color: #ffffff;
        }
        .chat-container {width: 100%;}

        /* Make selectbox feel clickable */
        .stSelectbox div[role="combobox"] {
            cursor: pointer;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    messages: list[ChatMessage] = st.session_state[SessionKey.MESSAGES.value]

    # Handle new user input first so this run already shows the new messages.
    user_input = st.chat_input("Ask a question or describe your issue...")

    if user_input:
        persona = classify_persona(user_input)
        st.session_state[SessionKey.PERSONA.value] = persona.value

        messages.append({"role": "user", "content": user_input})

        kb_snippet = retrieve_kb_snippet(user_input, kb)

        persona_profile: PersonaProfile | None = detect_persona_profile(
            client=client,
            conversation=messages,
        )
        st.session_state[SessionKey.PERSONA_PROFILE.value] = persona_profile

        assistant_reply = generate_response(
            client=client,
            persona=None if persona_profile is not None else persona.value,
            kb_snippet=kb_snippet,
            conversation=messages,
            persona_profile=persona_profile,
        )

        messages.append({"role": "assistant", "content": assistant_reply})

        if should_escalate(user_input, persona.value):
            # Increment escalation counter and generate ID
            counter = st.session_state[SessionKey.ESCALATION_COUNTER.value] + 1
            st.session_state[SessionKey.ESCALATION_COUNTER.value] = counter
            escalation_id = f"ESC-{counter:03d}"

            handoff = build_handoff_context(
                persona=persona.value,
                kb_snippet=kb_snippet,
                conversation=messages,
                escalation_id=escalation_id,
            )

            escalations = st.session_state[SessionKey.ESCALATIONS.value]
            escalations.append({"id": escalation_id, "context": handoff})
            if len(escalations) > 20:
                escalations.pop(0)
            st.session_state[SessionKey.ESCALATIONS.value] = escalations

            # Store latest context for potential backend processing, and log to terminal.
            st.session_state[SessionKey.HANDOFF_CONTEXT.value] = handoff
            print(f"[ESCALATION {escalation_id}]\n{handoff}\n{'-' * 40}")

            messages.append(
                {
                    "role": "assistant",
                    "content": (
                        "I have escalated your issue to a human supervisor. "
                        f"Escalation ID: {escalation_id}. "
                        "If you submit a formal complaint or email, include this ID so our team can quickly find your case."
                    ),
                }
            )

    # Sidebar reflects the most recent persona and escalations, including this turn.
    with st.sidebar:
        st.header("Session Info")
        current_persona = st.session_state.get(SessionKey.PERSONA.value) or "unknown"
        profile: PersonaProfile | None = st.session_state.get(SessionKey.PERSONA_PROFILE.value)

        if profile is not None:
            st.markdown(f"**Persona name:** {profile.get('name', '')}")
            st.markdown(profile.get("description", ""))
        else:
            st.markdown(f"**Detected persona:** {current_persona}")

        escalations = st.session_state.get(SessionKey.ESCALATIONS.value, [])
        if escalations:
            st.subheader("Escalations this session")
            ids = [e["id"] for e in escalations]
            # Default to the most recent escalation ID.
            selected_label = st.selectbox(
                "Select an escalation to view details",
                options=ids,
                index=len(ids) - 1,
            )

            selected = next(e for e in escalations if e["id"] == selected_label)
            st.code(selected["context"], language="text")
        else:
            st.markdown("No escalations yet.")

    # Now render all messages (including the one just sent) in a wide chat container.
    for msg in messages:
        is_user = msg["role"] == "user"
        alignment = "flex-end" if is_user else "flex-start"
        bubble_class = "chat-bubble-user" if is_user else "chat-bubble-bot"
        st.markdown(
            f"<div class='chat-container'><div class='chat-row' style='display:flex; justify-content:{alignment};'>"
            f"<div class='chat-bubble {bubble_class}'>"
            f"{msg['content']}"
            f"</div></div></div>",
            unsafe_allow_html=True,
        )


if __name__ == "__main__":
    main()
