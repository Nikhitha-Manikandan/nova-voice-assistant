import speech_recognition as sr

recognizer = sr.Recognizer()

with sr.Microphone() as source:
    print("Adjusting for background noise... please wait")
    recognizer.adjust_for_ambient_noise(source, duration=1)
    print("Listening... speak now!")
    audio = recognizer.listen(source)

try:
    text = recognizer.recognize_google(audio)
    print("You said:", text)
except sr.UnknownValueError:
    print("Sorry, I could not understand that.")
except sr.RequestError:
    print("Could not reach the speech service. Check your internet.")