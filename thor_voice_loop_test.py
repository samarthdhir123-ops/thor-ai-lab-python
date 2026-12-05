import pyttsx3

def reply(message):
    speaker = None

    try:
        speaker = pyttsx3.init("sapi5")
        speaker.setProperty("rate", 160)
        speaker.setProperty("volume", 1.0)

        speaker.say(message)
        speaker.runAndWait()

    except Exception as error:
        print("Voice error:", error)

    finally:
        if speaker:
            speaker.stop()


reply("Hello Samarth. Thor is online.")
reply("My voice system is working.")
reply("I can speak multiple responses.")