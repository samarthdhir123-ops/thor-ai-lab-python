import pyttsx3

engine = pyttsx3.init()

engine.setProperty("rate", 160)
engine.setProperty("volume", 1.0)

engine.say("Hello Samarth! Thor AI Lab voice system is online.")
engine.runAndWait()

print("Voice test completed successfully!")