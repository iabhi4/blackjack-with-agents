from pydantic import BaseModel, Field
from typing import List, Literal
from enum import Enum

class PlayerType(str, Enum):
    HUMAN = "HUMAN"
    AI = "AI"
    DEALER = "DEALER"

class PlayerStatus(str, Enum):
    ACTIVE = "ACTIVE"
    STAND = "STAND"
    BUST = "BUST"
    MAX_CARDS = "MAX_CARDS"

class UserMove(str, Enum):
    HIT = "HIT"
    STAND = "STAND"
    UNKNOWN = "UNKNOWN"

class Player(BaseModel):
    name: str
    type: PlayerType
    hand: List[int] = Field(default_factory=list)
    score: int = 0
    status: PlayerStatus = PlayerStatus.ACTIVE
    
    def add_card(self, card: int):
        self.hand.append(card)
        self.score += card
        self._update_status()

    def _update_status(self):
        if self.score > 21:
            self.status = PlayerStatus.BUST
        elif len(self.hand) >= 3: #Any player can draw a max of 3 cards in this game
            self.status = PlayerStatus.MAX_CARDS
    
    def reset_state(self):
        self.hand = []
        self.score = 0
        self.status = PlayerStatus.ACTIVE

class IntentResponse(BaseModel):
    move: UserMove = Field(description="The classified valid move.")
    confidence: float

class ContinueResponse(BaseModel):
    should_continue: bool = Field(description="True if user wants to play again, False otherwise.")

class AIDecision(BaseModel):
    reasoning: str
    action: Literal["HIT", "STAND"]