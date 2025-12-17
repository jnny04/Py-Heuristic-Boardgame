
import time
from multiprocessing import set_start_method
from game_models import Board
from game_entities import AIPlayer
from game_app import create_deck
import os

TOTAL_GAMES = 10       
LEVEL_P1 = 4           
LEVEL_P2 = 4           

def run_single_match(game_id, lvl_p1, lvl_p2):
    """Menjalankan satu pertandingan sampai selesai."""
    board = Board()
    player_colors = ['merah', 'biru']
    shared_deck = create_deck(player_colors)  
    
    p1 = AIPlayer(f"P1-Lvl{lvl_p1}", 'merah', shared_deck)
    p2 = AIPlayer(f"P2-Lvl{lvl_p2}", 'biru', shared_deck)
    
    p1.SEARCH_DEPTH = lvl_p1
    p2.SEARCH_DEPTH = lvl_p2
    
    players = [p1, p2]
    turn = 0
    move_count = 0
    max_moves = 81  
    
    while move_count < max_moves:
        current_player = players[turn]
        opponent = players[(turn + 1) % 2]
        
        opponent_colors = [opponent.color]
        card, row, col, ai_process, result_queue = current_player.choose_move(board, opponent_colors)
        
        if card is None and ai_process:
            ai_process.join() 
            if not result_queue.empty():
                best_move, _, _, _, _ = result_queue.get()
                if best_move:
                    idx, r, c = best_move
                    card = current_player.play_card(idx)
                    row, col = r, c
            
            if ai_process.is_alive(): ai_process.terminate()
            ai_process.close()
            result_queue.close()

        if card and board.place_card(row, col, card):
            current_player.draw_card()
            if board.check_win(current_player.color):
                return current_player.color 
            turn = (turn + 1) % 2
            move_count += 1
        else:
            break
            
    return "draw"

if __name__ == "__main__":
    try:
        set_start_method("spawn")
    except RuntimeError:
        pass

    print(f"--- MEMULAI BENCHMARK: {TOTAL_GAMES} Games ---")
    print(f"Skenario: Merah (Lvl {LEVEL_P1}) vs Biru (Lvl {LEVEL_P2})")
    print("Sedang memproses...", end="", flush=True)

    results = {'merah': 0, 'biru': 0, 'draw': 0}
    start_time = time.time()

    for i in range(TOTAL_GAMES):
        winner = run_single_match(i+1, LEVEL_P1, LEVEL_P2)
        results[winner] += 1
        
        if (i+1) % 5 == 0:
            print(f" {i+1}/{TOTAL_GAMES} ", end="", flush=True)

    end_time = time.time()
    duration = end_time - start_time

    print("\n\n--- HASIL AKHIR ---")
    print(f"Total Waktu  : {duration:.2f} detik")
    print(f"Merah (Lvl {LEVEL_P1}): {results['merah']} menang ({(results['merah']/TOTAL_GAMES)*100:.1f}%)")
    print(f"Biru  (Lvl {LEVEL_P2}): {results['biru']} menang ({(results['biru']/TOTAL_GAMES)*100:.1f}%)")
    print(f"Seri         : {results['draw']} kali")
    print("-------------------")