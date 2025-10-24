# -*- coding: utf-8 -*-
"""
Created on Thu May  8 12:04:02 2025

@author: Brent Thompson

Personal Script used to record audio notes which then are processed and 
automatically added to database. Running this script will:
    * Open audio port on device
    * Return audio as string for records
    * Create local SQLite Database and log
    * Utalize local generative AI to 
        * Summerize audio clip
        * Bin entry to appropriate table
        * Determine reminder dates
        
"""
from LocalAI.sqlite_operations import SQLiteDB
from langchain.chat_models import init_chat_model
from datetime import datetime 
import sounddevice as sd
import soundfile as sf
import speech_recognition as sr
import pandas as pd



def record_audio(persist=True, seconds=60):
    r = sr.Recognizer() # Smart boi
    if persist:
        fs = 44100  # Sample rate        
        myrecording = sd.rec(int(seconds * fs), samplerate=fs, channels=1)
        sd.wait()
        #sd.play(myrecording, samplerate=fs)
        #sd.wait()
        
        filename = "C:/Projects/LocalAI/recent_recording.wav"
        
        sf.write(filename, myrecording, fs) # save file after recording
        
        # Open the Audio File and Transcribe
        with sr.AudioFile(filename) as source:
            # listen for the data (load audio to memory)
            audio_data = r.record(source)
            # recognize (convert from speech to text)
            text = r.recognize_google(audio_data)
            print(text)
            return text
    else:
        with sr.Microphone() as source:
            # read the audio data from the default microphone
            audio_data = r.record(source, seconds)
            print("Recognizing...")
            # convert speech to text
            text = r.recognize_google(audio_data)
            print(text)
            return text


audio = record_audio(True)
timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")  

llm = init_chat_model("llama3.2:3b", model_provider="ollama")

messages = [
    ("system", "Decide if this message is for Home, Work, School, Family, ect. Return one single word"),
    ("human", f"{audio}"),
]

subject = llm.invoke(messages).content

messages = [
    ("system", f"You are a date parser. Return only one date as MMDDYYYY. Do not say anything else. Use {timestamp[0:4]} if not provided"),
    ("human", f"{audio}"),
]

date = llm.invoke(messages).content

messages = [
    ("system", "You are a personal assistant. Summerize the text provided in less than 5 words"),
    ("human", f"{audio}"),
]

summary = llm.invoke(messages).content

q = llm.invoke(messages)

run = q.response_metadata

q.response_metadata["ID"] = q.id
q.response_metadata["follow_up"] = date
q.response_metadata["subject"] = subject 
q.response_metadata["summary"] = summary 
q.response_metadata["transcript"] = audio 
q.response_metadata["timestamp"] = timestamp 

step = pd.DataFrame.from_dict([run])

columns = [
    'subject',
    'summary',
    'transcript',
    'timestamp',
    'follow_up',
    'model',
    'created_at',
    'done',
    'done_reason',
    'total_duration',
    'load_duration',
    'prompt_eval_count',
    'prompt_eval_duration',
    'eval_count',
    'eval_duration',
    'model_name',
    'ID']

submission = step[columns]

db = SQLiteDB("C:/Projects/LocalAI/AI_DB.db")

q = db.blank_insert_to_database(subject, submission)

