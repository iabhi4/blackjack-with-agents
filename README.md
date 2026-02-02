# Applied AI Blackjack Crew

A terminal based multi agent simulation where you compete against three AI personas in a simplified Blackjack game.

## How It's Built

`Engine`: A custom Python game loop manages state, strict rule enforcement (max 3 cards), and zero-card starts (game_engine.py).

`Brain`: Powered by Google Gemini 2.0 Flash via LangChain.

Architecture:

`Dealer Agent`: Acts as a secure interface, using a deterministic Intent Router to classify natural language (e.g., "Hit me" → HIT) and prevent prompt injection (crews.py).

`Competitor Crew`: Three distinct AI agents with unique system prompts simulating different risk profiles (Gambler, Actuary, Card Counter) (crews.py).

`Resilience`: Uses tenacity for exponential backoff, ensuring the app handles API rate limits gracefully without crashing (config.py).

### The Crew

`Sir Gambles-A-Lot`: Risk seeking; believes in momentum and "gut feelings."

`Acturian`: Risk averse; calculates probability of loss before moving.

`Sir Counts-A-Lot`: Uses a real Hi-Lo card counting algorithm to inform decisions.


### Prerequisites

Ensure you have Python 3.12+ installed.

## Setup

### Setup a venv
```
python -m venv .venv
source .venv/bin/activate
````

### Install dependencies
```
pip install langchain langchain-google-genai tenacity google-api-core pydantic
```


### Configure API Key
```
export GOOGLE_API_KEY="your_api_key_here"
```


### Play

```
python main.py
```

## Game Rules (Simplified)

Start: All players start with 0 cards.

Objective: Get highest score closest to 21 without going over.

Limit: Each player can pick a max of 3 cards.

Interaction: You must ask the AI Dealer to draw cards for you.
