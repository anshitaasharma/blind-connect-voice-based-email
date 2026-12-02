import json
import speech_recognition as sr
from gtts import gTTS
import os
import pygame
import time
import smtplib
import imaplib
import email
from email.header import decode_header
import sounddevice as sd
import numpy as np
import wavio
import re  # For cleaning email input

# ✅ Load users from file with error handling
def load_users():
    if not os.path.exists('users.json'):
        with open('users.json', 'w') as f:
            json.dump({}, f)

    with open('users.json', 'r') as f:
        try:
            users = json.load(f)
            if not isinstance(users, dict):
                raise ValueError("Invalid data format in users.json. Resetting to empty.")
            return users
        except (json.JSONDecodeError, ValueError):
            print("Error: users.json is invalid. Resetting file.")
            with open('users.json', 'w') as f:
                json.dump({}, f)
            return {}

# ✅ Save users to file
def save_users(users):
    with open('users.json', 'w') as f:
        json.dump(users, f, indent=4)

# ✅ Speak text using gTTS
def speak_text(text, language='en'):
    tts = gTTS(text=text, lang=language, slow=False)
    temp_file = "temp_output.mp3"
    tts.save(temp_file)

    pygame.mixer.init()
    pygame.mixer.music.load(temp_file)
    pygame.mixer.music.play()

    while pygame.mixer.music.get_busy():
        pygame.time.Clock().tick(10)

    pygame.mixer.quit()
    os.remove(temp_file)

# ✅ Listen and recognize speech
def listen(duration=5, fs=44100):
    recognizer = sr.Recognizer()
    print(f"Recording... ({duration} seconds)")
    recording = sd.rec(int(duration * fs), samplerate=fs, channels=1, dtype='int16')
    sd.wait()

    filename = "temp_input.wav"
    wavio.write(filename, recording, fs, sampwidth=2)

    with sr.AudioFile(filename) as source:
        audio = recognizer.record(source)

    try:
        speech = recognizer.recognize_google(audio).lower()
        print("You said:", speech)
        os.remove(filename)
        return speech
    except sr.UnknownValueError:
        print("Could not understand.")
        os.remove(filename)
        return None
    except sr.RequestError:
        print("Speech service down.")
        os.remove(filename)
        return None

# ✅ Process email input (handles double/triple and @gmail.com properly)
def process_email_input(raw_email):
    if raw_email is None:
        return None

    words = raw_email.lower().split()
    processed_email = ""
    i = 0
    while i < len(words):
        word = words[i]
        if word == "double" and i + 1 < len(words):
            processed_email += words[i + 1] * 2
            i += 2
        elif word == "triple" and i + 1 < len(words):
            processed_email += words[i + 1] * 3
            i += 2
        else:
            processed_email += word
            i += 1

    processed_email = processed_email.replace("attherate", "@")
    processed_email = processed_email.replace("atthered", "@")
    processed_email = processed_email.replace("at the rate", "@")
    processed_email = processed_email.replace("dot", ".")

    processed_email = re.sub(r'[^a-zA-Z0-9@._]', '', processed_email)

    # ✅ If domain is missing, append @gmail.com
    if not re.search(r'@\w+\.\w+', processed_email):
        processed_email += "@gmail.com"

    print(f"Processed Email: {processed_email}")
    return processed_email

# ✅ Process password input (handles double/triple)
def process_password_input(raw_password):
    if raw_password is None:
        return None

    words = raw_password.lower().split()
    processed_password = ""
    i = 0
    while i < len(words):
        word = words[i]
        if word == "double" and i + 1 < len(words):
            processed_password += words[i + 1] * 2
            i += 2
        elif word == "triple" and i + 1 < len(words):
            processed_password += words[i + 1] * 3
            i += 2
        else:
            processed_password += word
            i += 1

    print(f"Processed Password: {processed_password}")
    return processed_password

# ✅ Language selection
def choose_language():
    speak_text("Hello there! What would be your preferred language? Hindi or English.", 'en')
    language = listen(duration=5)
    if language == 'english':
        speak_text("You selected English. Welcome to the Voice-Based Email System.", 'en')
        return 'en'
    elif language == 'hindi':
        speak_text("आपने हिंदी चुनी है। वॉयस-बेस्ड ईमेल सिस्टम में आपका स्वागत है।", 'hi')
        return 'hi'
    else:
        speak_text("Invalid selection. Please try again.", 'en')
        return choose_language()

# ✅ Get or create user with username
def get_or_create_user(language):
    users = load_users()

    if language == 'en':
        speak_text("Please say your username.", language)
    else:
        speak_text("कृपया अपना उपयोगकर्ता नाम बताएं।", language)

    username = listen(duration=5)

    if username in users:
        if language == 'en':
            speak_text("Welcome back! Login successful.", language)
        else:
            speak_text("वापसी पर स्वागत है! लॉगिन सफल रहा।", language)

        email_id = users[username]['email']
        password = users[username]['password']
    else:
        if language == 'en':
            speak_text("New user detected. Please provide your email.", language)
        else:
            speak_text("नया उपयोगकर्ता मिला। कृपया अपना ईमेल बताएं।", language)

        email_id = spell_email(language)

        if language == 'en':
            speak_text("Please provide your password.", language)
        else:
            speak_text("कृपया अपना पासवर्ड बताएं।", language)

        password = spell_password(language)

        users[username] = {
            'email': email_id,
            'password': password
        }
        save_users(users)

        if language == 'en':
            speak_text("User registered successfully.", language)
        else:
            speak_text("उपयोगकर्ता सफलतापूर्वक पंजीकृत हुआ।", language)

    return email_id, password

# ✅ Spell functions
def spell_email(language):
    if language == 'en':
        speak_text("Please spell your email address.", language)
    else:
        speak_text("कृपया अपना ईमेल पता बताएं।", language)

    raw_email = listen(duration=15)
    return process_email_input(raw_email)

def spell_password(language):
    if language == 'en':
        speak_text("Please spell your password. Say 'double' if a letter repeats.", language)
    else:
        speak_text("कृपया अपना पासवर्ड बताएं। अगर कोई अक्षर दोहराया जाता है तो 'डबल' कहें।", language)

    raw_password = listen(duration=15)
    return process_password_input(raw_password)

def spell_recipient_email(language):
    if language == 'en':
        speak_text("Please spell the recipient's email address.", language)
    else:
        speak_text("कृपया प्राप्तकर्ता का ईमेल पता बताएं।", language)

    raw_email = listen(duration=15)
    return process_email_input(raw_email)

def get_email_subject(language):
    if language == 'en':
        speak_text("What is the subject of your email?", language)
    else:
        speak_text("आपके ईमेल का विषय क्या है?", language)

    subject = listen(duration=10)
    return subject if subject else "No Subject"

def get_email_body(language):
    if language == 'en':
        speak_text("What is the message of your email?", language)
    else:
        speak_text("आपके ईमेल का संदेश क्या है?", language)

    body = listen(duration=20)
    return body if body else "No Message"

# ✅ Compose and send email
def compose_mail(language, email_id, password):
    recipient_email = spell_recipient_email(language)
    subject = get_email_subject(language)
    body = get_email_body(language)

    send_email(email_id, password, recipient_email, subject, body, language)

# ✅ Send email function
def send_email(email_id, password, recipient_email, subject, body, language):
    if language == 'en':
        speak_text(f"Sending email to {recipient_email}.", language)
    else:
        speak_text(f"{recipient_email} को ईमेल भेजा जा रहा है।", language)

    try:
        server = smtplib.SMTP("smtp.gmail.com", 587)
        server.starttls()
        server.login(email_id, password)

        message = f"Subject: {subject}\n\n{body}"
        server.sendmail(email_id, recipient_email, message)
        server.quit()

        if language == 'en':
            speak_text("Email sent successfully.", language)
        else:
            speak_text("ईमेल सफलतापूर्वक भेजा गया।", language)

    except Exception as e:
        print(f"Error sending email: {e}")
        if language == 'en':
            speak_text("Error sending the email. Please try again.", language)
        else:
            speak_text("ईमेल भेजने में त्रुटि। कृपया पुनः प्रयास करें।", language)

# ✅ Check inbox
def check_inbox(language, email_id, password):
    if language == 'en':
        speak_text("Checking your inbox.", language)
    else:
        speak_text("आपका इनबॉक्स जांचा जा रहा है।", language)

    try:
        mail = imaplib.IMAP4_SSL("imap.gmail.com")
        mail.login(email_id, password)
        mail.select("inbox")

        status, messages = mail.search(None, "ALL")
        messages = messages[0].split()

        if not messages:
            if language == 'en':
                speak_text("Your inbox is empty.", language)
            else:
                speak_text("आपका इनबॉक्स खाली है।", language)
            return

        latest_email_id = messages[-1]
        status, msg_data = mail.fetch(latest_email_id, "(RFC822)")

        for response_part in msg_data:
            if isinstance(response_part, tuple):
                msg = email.message_from_bytes(response_part[1])

                subject = decode_header(msg["subject"])[0][0]
                if isinstance(subject, bytes):
                    subject = subject.decode()

                from_ = decode_header(msg.get("from"))[0][0]
                if isinstance(from_, bytes):
                    from_ = from_.decode()

                body = ""

                if msg.is_multipart():
                    for part in msg.walk():
                        content_type = part.get_content_type()
                        content_disposition = str(part.get("Content-Disposition"))

                        if content_type == "text/plain" and "attachment" not in content_disposition:
                            body += part.get_payload(decode=True).decode(errors='ignore')
                else:
                    body = msg.get_payload(decode=True).decode(errors='ignore')

                if not body:
                    body = "No message body found." if language == 'en' else "कोई संदेश नहीं मिला।"

                print(f"From: {from_}")
                print(f"Subject: {subject}")
                print(f"Body: {body}")

                if language == 'en':
                    speak_text(f"The latest email is from {from_}. Subject is {subject}. Body is {body}", language)
                else:
                    speak_text(f"नवीनतम ईमेल {from_} से है। विषय है {subject}। संदेश है {body}", language)

        mail.logout()

    except Exception as e:
        print(f"Inbox check error: {e}")
        if language == 'en':
            speak_text("Error checking inbox. Please try again.", language)
        else:
            speak_text("इनबॉक्स जांचने में त्रुटि। कृपया पुनः प्रयास करें।", language)

# ✅ Main function with 10 loops and exit option
def main():
    language = choose_language()
    email_id, password = get_or_create_user(language)

    for _ in range(10):
        if language == 'en':
            speak_text("What would you like to do? Say 'Compose', 'Inbox', or 'Exit'.", language)
        else:
            speak_text("आप क्या करना चाहेंगे? 'कंपोज', 'इनबॉक्स', या 'एग्जिट' कहें।", language)

        option = listen(duration=5)

        if option is None:
            if language == 'en':
                speak_text("I couldn't understand. Please try again.", language)
            else:
                speak_text("मैं समझ नहीं पाया। कृपया पुनः प्रयास करें।", language)
            continue

        if 'compose' in option:
            compose_mail(language, email_id, password)
        elif 'check inbox' in option or 'inbox' in option:
            check_inbox(language, email_id, password)
        elif 'exit' in option:
            if language == 'en':
                speak_text("Exiting the program. Goodbye!", language)
            else:
                speak_text("कार्यक्रम बंद किया जा रहा है। अलविदा!", language)
            break
        else:
            if language == 'en':
                speak_text("Invalid option. Please say Compose, Inbox, or Exit.", language)
            else:
                speak_text("अमान्य विकल्प। कृपया 'कंपोज', 'इनबॉक्स', या 'एग्जिट' कहें।", language)

if __name__ == "__main__":
    main()
