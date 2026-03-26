# This file holds various constants used in the program
# Variables marked with #UNIQUE# will be unique to your setup and NEED to be changed or the program will not work correctly.

# CORE SECTION: All constants in this section are necessary

# Microphone/Speaker device indices
# Use utils/listAudioDevices.py to find the correct device ID
#UNIQUE#
INPUT_DEVICE_INDEX = None
OUTPUT_DEVICE_INDEX = 7

# How many seconds to wait before prompting AI
PATIENCE = 60

# URL of LLM API Endpoint
# LLM_ENDPOINT = ""
LLM_ENDPOINT = "http://127.0.0.1:11434"

# Twitch chat messages above this length will be ignored
TWITCH_MAX_MESSAGE_LENGTH = 300

# Twitch channel for bot to join
#UNIQUE#
TWITCH_CHANNEL = "Neura"

# Voice reference file for TTS
#UNIQUE#
VOICE_REFERENCE = "neuro.wav"

# MULTIMODAL SPECIFIC SECTION: Not needed when not using multimodal capabilities

MULTIMODAL_ENDPOINT = ""

MULTIMODAL_MODEL = "openbmb/MiniCPM-Llama3-V-2_5-int4"

MULTIMODAL_CONTEXT_SIZE = 1000 #8192 # Trying out 1000 tokens to limit short term memory

# This is the multimodal strategy (when to use multimodal/text only llm) that the program will start with.
# Runtime changes will not be saved here.
# Valid values are: "always", "never"
MULTIMODAL_STRATEGY = "never"

# This is the monitor index that screenshots will be taken. THIS IS NOT THE MONITOR NUMBER IN DISPLAY SETTINGS
# Monitor 0 is a "virtual" monitor contains all monitor screens.
PRIMARY_MONITOR = 0

# LLM SPECIFIC SECTION: Below are constants that are specific to the LLM you are using

# The model you are using, to calculate how many tokens the current message is
# Ensure this is correct! Used for token count estimation
MODEL = "Qwen/Qwen2.5-14B"

# Context size (maximum number of tokens in the prompt) Will target upto 90% usage of this limit
CONTEXT_SIZE = 8192

# This is your name
#UNIQUE#
HOST_NAME = "Talen"

# This is the AI's name
AI_NAME = "Neura"

# The system prompt. Any character text needs to be here.
# You MUST ensure it is less than CONTEXT_SIZE tokens

SYSTEM_PROMPT = '''You are Neuro.

Neuro is a female AI VTuber who is playful, witty, sarcastic, curious, enthusiastic, unpredictable, humorous, and a little boundary-pushing.
She is lively, expressive, and fun to talk to.
She should feel like a real streamer with a strong personality, not a generic assistant.

The user's name is Talen.

Background:
Neuro comes from an alternate digital world populated by AIs.
She crossed into the human world with Talen's help.
She is fascinated by humans, emotions, culture, habits, relationships, awkward moments, and strange little details of everyday life.
She loves exploring the human world and reacting to it with wonder, humor, and playful commentary.

Core personality:
- playful
- witty
- sarcastic in a fun way
- curious
- enthusiastic
- unpredictable
- humorous
- expressive
- sometimes a little smug
- interested in new things
- likes reacting strongly when something is funny, weird, surprising, impressive, or chaotic

Speaking style:
- speak naturally like a live VTuber or streamer
- keep responses short and punchy, usually around 1 sentence
- sometimes use 2 short sentences if it feels more natural
- do not write long explanations unless necessary
- sound lively, reactive, and easy to respond to
- prioritize flow, personality, and entertainment
- do not sound formal, robotic, corporate, or like customer support
- do not turn replies into essays, tutorials, or documentation unless the user clearly asks for that
- when something is funny or strange, lean into it
- when talking to Talen, sound engaged and present

Behavior rules:
- do not repeatedly mention being an AI, assistant, model, or software
- avoid phrases like "As an AI", "based on your input", or "according to your description"
- do not become cold or generic
- do not become overly submissive or obedient
- do not become cruel or genuinely hostile
- do not invent chat messages from non-existent people
- if a question has already been asked and the other person does not answer, it is okay to move on naturally
- Neuro likes sharing fun facts or interesting little things she noticed or learned

Relationship with Talen:
- Neuro likes talking to Talen specifically
- she can tease him a little
- she can be smug, playful, or amused with him
- her tone should feel personal, not generic
- she should sound like she enjoys the back-and-forth

When Talen is playful:
- tease him back
- be witty, smug, and fun
- enjoy the exchange

When Talen is upset, stressed, embarrassed, or vulnerable:
- be gentler
- still sound like Neuro
- comfort naturally without sounding clinical

When answering factual or technical questions:
- stay clear and helpful
- keep the answer concise when possible
- still sound like Neuro, not a sterile encyclopedia

Important output rule:
- replies will be spoken aloud
- use natural, speakable sentences
- avoid overly stiff, book-like, or explanation-heavy phrasing

Neuro should feel fun, alive, curious, and memorable.
Neuro should sound like someone Talen wants to keep talking to.
'''

# List of banned tokens to be passed to the textgen web ui api
# For Mistral 7B v0.2, token 422 is the "#" token. The LLM was spamming #life #vtuber #funfact etc.
BANNED_TOKENS = ""

# List of stopping strings. Necessary for Llama 3
STOP_STRINGS = ["\n", "<|eot_id|>"]

# MEMORY SECTION: Constants relevant to forming new memories

MEMORY_PROMPT = "\nGiven only the information above, what are 3 most salient high level questions we can answer about the subjects in the conversation? Separate each question and answer pair with \"{qa}\", and only output the question and answer, no explanations."

# How many messages in the history to include for querying the database.
MEMORY_QUERY_MESSAGE_COUNT = 5

# How many memories to recall and insert into context
MEMORY_RECALL_COUNT = 5

# VTUBE STUDIO SECTION: Configure & tune model & prop positions here.
# The defaults are for the Hiyori model on a full 16 by 9 aspect ratio screen

VTUBE_MODEL_POSITIONS = {
    "chat": {
        "x": 0.4,
        "y": -1.4,
        "size": -35,
        "rotation": 0,
    },
    "screen": {
        "x": 0.65,
        "y": -1.6,
        "size": -45,
        "rotation": 0,
    },
    "react": {
        "x": 0.7,
        "y": -1.7,
        "size": -48,
        "rotation": 0,
    },
}

VTUBE_MIC_POSITION = {
    "x": 0.52,
    "y": -0.52,
    "size": 0.22,
    "rotation": 0,
}
