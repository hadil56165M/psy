import streamlit as st
import json
import random
from datetime import datetime

# ---------------- Load data ---------------- #
with open("data.json", "r", encoding="utf-8") as f:
    db = json.load(f)

st.set_page_config(page_title="🧠 PsyFriend - Your Mental Health Buddy", layout="wide")
st.title("🧠 PsyFriend - Your Mental Health Buddy")
st.markdown("Hey there! I'm here to listen and chat with you about anything you're going through 💬")

# ---------------- Session State ---------------- #
if "history" not in st.session_state:
    st.session_state.history = [
        {"bot": "Hey there! 👋 I'm so glad you reached out. How are you feeling today? You can tell me anything - I'm here to listen without judgment."}
    ]
if "quiz_started" not in st.session_state:
    st.session_state.quiz_started = False
if "quiz_submitted" not in st.session_state:
    st.session_state.quiz_submitted = False
if "quiz_answers" not in st.session_state:
    st.session_state.quiz_answers = [None] * len(db["quiz"])
if "quiz_displayed" not in st.session_state:
    st.session_state.quiz_displayed = False
if "last_bot_response" not in st.session_state:
    st.session_state.last_bot_response = ""
if "user_message_count" not in st.session_state:
    st.session_state.user_message_count = 0
if "user_name" not in st.session_state:
    st.session_state.user_name = "friend"

# ---------------- Functions ---------------- #
def detect_symptoms(text):
    detected = []
    for symptom, keywords in db["symptoms_keywords"].items():
        if any(word.lower() in text.lower() for word in keywords):
            detected.append(symptom)
    return detected

def get_friendly_advice(level):
    """Get friendly, conversational advice"""
    advice_lists = {
        "Low": [
            "That's awesome that you're doing okay! Maybe try doing one small thing you enjoy today - even just 10 minutes of something fun can make a difference!",
            "You're managing well! Remember to give yourself credit for the good moments. How about treating yourself to something nice today?",
            "Glad to hear you're feeling stable! Keeping a simple gratitude journal where you write one good thing each day can really help maintain this positive energy!"
        ],
        "Medium": [
            "I know things feel heavy right now. Let's try breaking things down - what's one small step you could take today to feel a tiny bit better?",
            "It's completely okay to have rough days. When I feel overwhelmed, I find that talking to someone I trust or even just going for a short walk helps clear my mind. Want to try that?",
            "I hear you, and it sounds really tough. Remember to be kind to yourself - you're doing better than you think. Maybe we could brainstorm some simple self-care ideas together?"
        ],
        "High": [
            "I'm really concerned about you, and I want you to know you're not alone in this. Let's think about who you could reach out to for support - maybe a friend, family member, or counselor?",
            "This sounds incredibly difficult, and I'm proud of you for sharing this with me. Let's focus on getting through today, just one hour at a time. What's one thing that might help you feel even a little bit better right now?",
            "I can hear how much pain you're in. Please know that there are people who want to help. Would you be open to talking to a professional? I can help you think about how to take that first step."
        ]
    }
    return random.sample(advice_lists[level], k=min(2, len(advice_lists[level])))

def calculate_depression_percentage(score, max_score):
    return int((score / max_score) * 100)

def get_friend_response(user_input, detected_symptoms, depression_level=None):
    """Generate friendly, supportive responses like a good friend would"""
    
    # Extract name if mentioned
    if "my name is" in user_input.lower():
        name_part = user_input.lower().split("my name is")[1].strip().split()[0]
        st.session_state.user_name = name_part.capitalize()
        return f"Nice to meet you, {st.session_state.user_name}! 😊 Thanks for sharing that with me. So tell me, what's been on your mind lately?"
    
    # Greeting responses
    greetings = ["hello", "hi", "hey", "good morning", "good afternoon", "good evening"]
    if any(greet in user_input.lower() for greet in greetings):
        return random.choice([
            "Hey! 👋 Thanks for stopping by to chat. How's your day going?",
            "Hi there! 😄 I was just thinking about you. What's new in your world?",
            "Hello! So glad you're here. How are you really feeling today?"
        ])
    
    # Check for emotional keywords with friendly responses
    emotional_words = {
        "sad": [
            "I'm really sorry you're feeling sad 😔. Want to talk more about what's going on? Sometimes just sharing can make things feel a little lighter.",
            "Aw, I hate hearing that you're sad. Remember that it's okay to feel this way - all feelings are valid. What's been bothering you the most?",
            "Sending you a virtual hug 🤗. Sadness can feel really heavy. Is there anything specific that's been bringing you down lately?"
        ],
        "anxious": [
            "Anxiety can be so overwhelming, I get it 😥. Let's breathe through this together. What's making you feel anxious right now?",
            "I know that anxious feeling all too well. It helps me to break things down - what's one small thing that might help you feel a bit calmer?",
            "Anxiety is tough, but you're tougher! Let's talk through what's worrying you - sometimes saying it out loud makes it feel less scary."
        ],
        "angry": [
            "It sounds like you're really frustrated 😠. That's completely understandable. Want to vent about what happened? I'm all ears!",
            "Anger can be so consuming. I'm here to listen if you want to get it all off your chest. What's got you feeling this way?",
            "I hear the anger in your words, and that's okay! Everyone gets mad sometimes. What would help you feel heard right now?"
        ],
        "tired": [
            "Feeling tired can make everything seem harder 😴. Are you getting enough rest? Remember to be gentle with yourself when you're exhausted.",
            "I get so run down when I'm tired too. Maybe we could think of one small way to give yourself a break today? You deserve it!",
            "Tiredness can really drain your energy. What's been keeping you from getting proper rest? Sometimes just acknowledging it helps."
        ],
        "stressed": [
            "Stress is the worst! 😫 I'm here to help you carry some of that weight. What's feeling most overwhelming right now?",
            "When I'm stressed, I try to focus on just one thing at a time. What's the biggest stressor for you today? Maybe we can tackle it together.",
            "Stress can feel like too much to handle alone. Let's break it down - what's one small thing we could do to make today a bit easier?"
        ],
        "lonely": [
            "I'm so sorry you're feeling lonely 🫂. Please know that I'm here for you, and you matter so much. Want to tell me more about how you're feeling?",
            "Loneliness can be really painful. I'm glad you reached out! What would help you feel more connected right now?",
            "You're not alone in feeling lonely - I've been there too. Let's chat about what's been going on. I'm really interested in hearing about your world."
        ],
        "overwhelmed": [
            "When everything feels like too much, it helps to focus on just the next breath 🌬️. What's feeling most overwhelming? Let's take it one step at a time.",
            "I get overwhelmed too sometimes. It helps me to make a super simple list of just 1-3 small things. Want to try that together?",
            "Overwhelm is so real! Remember you don't have to figure everything out right now. What's one tiny thing that might help you feel more grounded?"
        ],
        "happy": [
            "Yay! 😄 I'm so glad you're feeling happy! That's awesome! What's bringing you joy today?",
            "This makes me smile! 😊 Happiness is wonderful - soak it all in! Want to share what's making you feel good?",
            "I love hearing that you're happy! 🎉 Celebrate those good feelings - you deserve them! What's been going well for you?"
        ],
        "good": [
            "That's great to hear! 🌟 I'm really happy for you. What's been going well in your life lately?",
            "Awesome! 😎 It's so good to hear you're doing well. Want to share what's been making you feel good?",
            "Yay! I'm smiling hearing this! 😊 Keep riding that positive wave - you deserve all the good feelings!"
        ]
    }
    
    for emotion, responses in emotional_words.items():
        if emotion in user_input.lower():
            return random.choice(responses)
    
    # If symptoms detected, respond with friendly concern
    if detected_symptoms:
        symptom_text = ", ".join(detected_symptoms)
        friendly_concerns = [
            f"I noticed you mentioned {symptom_text}. That sounds really tough 😔. How long have you been dealing with this?",
            f"It sounds like you're going through a lot with {symptom_text}. I'm here to listen if you want to share more about how this has been affecting you.",
            f"Thanks for being open about {symptom_text}. That takes courage! How has this been impacting your daily life?"
        ]
        return random.choice(friendly_concerns)
    
    # If depression level is known, give supportive feedback
    if depression_level:
        level_responses = {
            "Low": [
                "That's really encouraging! Your results show you're managing well overall 🌈. Let's keep building on that positive energy!",
                "Great news! Your assessment shows you're in a good place mentally 🌟. Remember to celebrate these wins!",
                "Awesome! Your results look positive ☀️. Let's think about how we can maintain this good mental space!"
            ],
            "Medium": [
                "Thanks for being honest in your answers. It looks like you're carrying some heavy stuff right now 🫂. Let's work through this together, one step at a time.",
                "I can see from your results that things have been challenging lately. Remember, it's okay to not be okay sometimes. I'm here to support you through this.",
                "Your results show you're going through a tough patch. I want you to know I'm in your corner and we'll get through this together 💪."
            ],
            "High": [
                "I'm really glad you trusted me enough to share this 🫂. Your results show you're dealing with a lot, and I want you to know I'm taking this seriously with you.",
                "Thank you for being so courageous in sharing this. I can see you're in real pain, and I want to help you find the support you deserve.",
                "I'm here with you, and I can see how much you're struggling from your results. Let's focus on getting you the help and support that can make a difference."
            ]
        }
        return random.choice(level_responses.get(depression_level, "Thanks for sharing that with me. How are you feeling now compared to when we started talking?"))
    
    # Default friendly responses
    default_responses = [
        "Thanks for sharing that with me 💭. How does that make you feel?",
        "I appreciate you opening up to me about this 🫂. Can you tell me more about what's going on?",
        "That sounds really challenging 😔. What thoughts come up for you when you experience this?",
        "I'm listening, and I really care about what you're going through ❤️. Help me understand more about your experience.",
        "Your feelings make complete sense 💫. Let's explore this together - what would be most helpful to talk about right now?",
        "That must be really difficult to carry 😥. How long have you been feeling this way?",
        "Thank you for trusting me with this 🤝. What would you like to focus on in our chat today?",
        "I hear you, and I'm taking this seriously 🌷. What's been the hardest part about this for you?",
        "You're being so brave by sharing this 🦋. What do you think might help you feel even a little bit better?",
        "I'm really glad you're talking to me about this 🌈. What would support look like for you right now?"
    ]
    
    return random.choice(default_responses)

# ---------------- Layout ---------------- #
col1, col2 = st.columns([2, 1])

with col1:
    st.markdown("### 💬 Let's Chat!")
    
    # Display Chat History with friendly styling
    for chat in st.session_state.history:
        if "user" in chat:
            st.markdown(f"""
            <div style='text-align: right; 
                        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                        color:white;
                        padding:12px; 
                        border-radius:18px 18px 5px 18px; 
                        margin:10px 0;
                        box-shadow: 3px 3px 10px rgba(0,0,0,0.2);
                        font-family: Arial, sans-serif;'>
                {chat['user']}
            </div>
            """, unsafe_allow_html=True)
        if "bot" in chat:
            st.markdown(f"""
            <div style='text-align: left; 
                        background: linear-gradient(135deg, #ff9a9e 0%, #fecfef 100%); 
                        color:#333;
                        padding:12px; 
                        border-radius:18px 18px 18px 5px; 
                        margin:10px 0;
                        box-shadow: 3px 3px 10px rgba(0,0,0,0.2);
                        font-family: Arial, sans-serif;
                        border: 2px solid #ff9a9e;'>
                {chat['bot']}
            </div>
            """, unsafe_allow_html=True)

    # User Input with friendly styling
    st.markdown("---")
    user_input = st.text_area(
        "Type your message here...",
        placeholder="Share what's on your mind... no judgment here! 💭",
        key="user_input",
        height=80
    )
    
    col_btn1, col_btn2 = st.columns([3, 1])
    with col_btn1:
        if st.button("Send Message 💬", use_container_width=True, type="primary"):
            if user_input.strip():
                st.session_state.history.append({"user": user_input})
                st.session_state.user_message_count += 1
                
                # Only respond if user has sent a message
                detected = detect_symptoms(user_input)
                depression_level = None
                
                # Check if we have quiz results
                if st.session_state.quiz_submitted:
                    score = sum(1 for ans in st.session_state.quiz_answers if ans == "Yes")
                    max_score = len(db["quiz"])
                    depression_percentage = calculate_depression_percentage(score, max_score)
                    if score <= 1:
                        depression_level = "Low"
                    elif score <= 3:
                        depression_level = "Medium"
                    else:
                        depression_level = "High"
                
                # Generate friendly response
                bot_response = get_friend_response(user_input, detected, depression_level)
                
                # Avoid repeating the same response
                if bot_response != st.session_state.last_bot_response:
                    st.session_state.history.append({"bot": bot_response})
                    st.session_state.last_bot_response = bot_response
                
                # Suggest quiz if symptoms detected and not already done
                if detected and not st.session_state.quiz_displayed and st.session_state.user_message_count >= 2:
                    quiz_suggestions = [
                        "I'm noticing some patterns in what you're sharing. Would you be open to taking a quick check-in quiz? It might help us understand what kind of support would be most helpful!",
                        "Based on what you're telling me, I wonder if a quick self-check might be useful. It's not a diagnosis, just a way to understand your current feelings better. Want to give it a try?",
                        "I hear some things that might benefit from a little more understanding. There's a simple quiz we could do together - no pressure, but it might help us figure out the best way to support you!"
                    ]
                    st.session_state.history.append({"bot": random.choice(quiz_suggestions)})
                    st.session_state.quiz_displayed = True
                
                st.rerun()
            else:
                st.warning("Please type a message before sending!")
    
    with col_btn2:
        if st.button("Clear Chat 🗑️", use_container_width=True):
            st.session_state.history = [
                {"bot": "Hey there! 👋 I'm so glad you reached out. How are you feeling today? You can tell me anything - I'm here to listen without judgment."}
            ]
            st.session_state.user_message_count = 0
            st.session_state.last_bot_response = ""
            st.rerun()

with col2:
    st.markdown("### 📊 Quick Check-In")
    
    # Depression Quiz Section
    if not st.session_state.quiz_started and not st.session_state.quiz_submitted:
        st.markdown("""
        <div style='background: linear-gradient(135deg, #a8edea 0%, #fed6e3 100%); 
                    padding:20px; 
                    border-radius:15px; 
                    margin:10px 0;
                    box-shadow: 3px 3px 10px rgba(0,0,0,0.1);
                    border: 2px solid #a8edea;'>
            <h4 style='color: #333; text-align: center;'>💭 Quick Mood Check</h4>
            <p style='color: #666; text-align: center;'>Just a simple check-in to understand how you've been feeling lately</p>
        </div>
        """, unsafe_allow_html=True)
        
        if st.button("Start Quick Check-In 📝", use_container_width=True):
            st.session_state.quiz_started = True
            st.rerun()
    
    # Quiz in progress
    if st.session_state.quiz_started and not st.session_state.quiz_submitted:
        st.markdown("### 💭 How Have You Been Feeling?")
        st.markdown("*Take your time - there are no right or wrong answers*")
        
        for i, q in enumerate(db["quiz"]):
            st.session_state.quiz_answers[i] = st.radio(
                q,
                ["Select option", "Yes", "No"],
                key=f"quiz_{i}",
                index=0 if st.session_state.quiz_answers[i] is None else 
                     (1 if st.session_state.quiz_answers[i] == "Yes" else 2)
            )
        
        col_btn1, col_btn2 = st.columns(2)
        with col_btn1:
            if st.button("See My Results 🌟", use_container_width=True, type="primary"):
                # Check if all questions are answered
                if any(ans == "Select option" or ans is None for ans in st.session_state.quiz_answers):
                    st.error("Please answer all questions before submitting - I want to make sure I understand you properly!")
                else:
                    st.session_state.quiz_submitted = True
                    st.rerun()
        with col_btn2:
            if st.button("Maybe Later", use_container_width=True):
                st.session_state.quiz_started = False
                st.rerun()
    
    # Quiz Results
    if st.session_state.quiz_submitted:
        score = sum(1 for ans in st.session_state.quiz_answers if ans == "Yes")
        max_score = len(db["quiz"])
        depression_percentage = calculate_depression_percentage(score, max_score)
        
        if score <= 1:
            level = "Low"
            color = "#4CAF50"
            emoji = "🌈"
        elif score <= 3:
            level = "Medium"
            color = "#FF9800"
            emoji = "🌤️"
        else:
            level = "High"
            color = "#F44336"
            emoji = "🫂"
        
        st.markdown(f"""
        <div style='background: linear-gradient(135deg, #a8edea 0%, #fed6e3 100%); 
                    padding:20px; 
                    border-radius:15px; 
                    margin:10px 0;
                    box-shadow: 3px 3px 10px rgba(0,0,0,0.1);
                    border: 2px solid {color};'>
            <h3 style='color: {color}; text-align: center;'>{emoji} Your Check-In Results</h3>
            <div style='text-align: center; margin: 20px 0;'>
                <div style='font-size: 48px; color: {color}; font-weight: bold;'>{depression_percentage}%</div>
                <div style='font-size: 20px; color: {color};'>Current Level: {level}</div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("### 💕 Support Ideas")
        advice_list = get_friendly_advice(level)
        for i, tip in enumerate(advice_list):
            st.markdown(f"""
            <div style='background: linear-gradient(135deg, #d4fc79 0%, #96e6a1 100%); 
                        padding:15px; 
                        border-radius:10px; 
                        margin:8px 0;
                        box-shadow: 2px 2px 5px rgba(0,0,0,0.1);
                        border-left: 4px solid {color};'>
                <b>Idea {i+1}:</b> {tip}
            </div>
            """, unsafe_allow_html=True)
        
        if st.button("Take Check-In Again", use_container_width=True):
            st.session_state.quiz_submitted = False
            st.session_state.quiz_started = True
            st.session_state.quiz_answers = [None] * len(db["quiz"])
            st.session_state.quiz_displayed = False
            st.rerun()

# ---------------- Footer ---------------- #
st.markdown("---")
st.markdown(
    "<div style='text-align: center; color: #666; padding: 20px;'>"
    "💖 Remember: I'm here as your friend to listen and support you. If you're ever in crisis, please reach out to professional help - you deserve all the support in the world!"
    "</div>", 
    unsafe_allow_html=True
)