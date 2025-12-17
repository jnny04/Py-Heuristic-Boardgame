
from collections import deque
from copy import deepcopy
from multiprocessing import Process, Queue

from ai_worker import ai_heuristic_worker
from game_models import Card

class Player:
    """
    Representasi seorang pemain.
    """
    def __init__(self, name, color, deck):
        self.name = name
        self.color = color
        self.hand = []
        self.deck = deck
        self.draw_initial_cards()

    def draw_initial_cards(self):
        while len(self.hand) < 3 and self.deck:
            self.draw_card()
            
    def draw_card(self):
        """Mengambil satu kartu dari dek jika masih ada."""
        if self.deck and len(self.hand) < 3: 
            
            self.hand.append(self.deck.popleft())
            
    def play_card(self, card_index):
        if 0 <= card_index < len(self.hand):
            return self.hand.pop(card_index)
        return None

class AIPlayer(Player):
    """
    Representasi pemain AI.
    """
    def __init__(self, name, color, deck):
        super().__init__(name, color, deck)
        self.SEARCH_DEPTH = 3 

    def choose_move(self, board, opponent_colors):
        """
        Memulai proses worker untuk memilih langkah terbaik.
        """
        if board.is_board_empty():
             self.hand.sort(key=lambda c: c.value, reverse=True)
             if self.hand:
                 best_card_index = 0
                 card_to_play = self.play_card(best_card_index)
                 return card_to_play, 4, 4, None, None
             
        result_queue = Queue()
        
        ai_process = Process(target=ai_heuristic_worker, args=(
            deepcopy(board), 
            self.color,
            deepcopy(self.hand),
            opponent_colors, 
            self.SEARCH_DEPTH,
            result_queue
        ))
        
        ai_process.start()
        
        return None, -1, -1, ai_process, result_queue

    