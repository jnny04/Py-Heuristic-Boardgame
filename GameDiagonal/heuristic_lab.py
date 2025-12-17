import math
from copy import deepcopy
from game_models import Board, Card

from ai_worker import (
    _count_sequences_worker, 
    _evaluate_board_weighted, 
    _get_possible_moves_global,
    evaluate_single_move
)

def bedah_skor(board, ai_color, opp_colors, level):
    """
    Fungsi pembantu untuk melihat detail kenapa skornya sekian.
    Ini adalah versi 'verbose' dari _evaluate_board_weighted.
    """
    if level == 2:
        weights = {'ai_3': 10, 'ai_2': 2, 'opp_3': 1, 'opp_2': 1}
    elif level == 4: 
        weights = {'ai_3': 20, 'ai_2': 5, 'opp_3': 50, 'opp_2': 10}
    else: 
        weights = {'ai_3': 10, 'ai_2': 2, 'opp_3': 10, 'opp_2': 2}

    ai_3 = _count_sequences_worker(board, ai_color, 3)
    ai_2 = _count_sequences_worker(board, ai_color, 2)
    opp_3 = 0
    opp_2 = 0
    for oc in opp_colors:
        opp_3 += _count_sequences_worker(board, oc, 3)
        opp_2 += _count_sequences_worker(board, oc, 2)

    score = (ai_3 * weights['ai_3']) + (ai_2 * weights['ai_2']) - \
            (opp_3 * weights['opp_3']) - (opp_2 * weights['opp_2'])
            
    return {
        'total': score,
        'detail': f"(AI_3seq: {ai_3}x{weights['ai_3']}) + (AI_2seq: {ai_2}x{weights['ai_2']}) - "
                  f"(OPP_3seq: {opp_3}x{weights['opp_3']}) - (OPP_2seq: {opp_2}x{weights['opp_2']})"
    }

def jalankan_lab(judul_skenario, setup_board_func, ai_hand, ai_color, opp_colors, level):
    print(f"\n========================================================")
    print(f"SKENARIO: {judul_skenario}")
    print(f"Level AI: {level} | Kartu Tangan: {ai_hand}")
    print(f"========================================================")
    
    board = Board()
    setup_board_func(board)
    
    moves = _get_possible_moves_global(board, ai_hand, ai_color)
    
    print(f"Menganalisis {len(moves)} kemungkinan langkah legal...")
    results = []

    for move in moves:
        idx, r, c = move
        card = ai_hand[idx]
        
        temp_board = deepcopy(board)
        
        if temp_board.place_card(r, c, card):
            raw_score, _ = evaluate_single_move(move, board, ai_hand, ai_color, opp_colors, level)
            
            if raw_score == 10000:
                analisis = "[PRIORITAS UTAMA] Menang Instan"
            elif raw_score == 9000:
                analisis = "[PRIORITAS KEDUA] Blokir Kemenangan Lawan (Critical Block)"
            else:
                
                analisis = bedah_skor(temp_board, ai_color, opp_colors, level)['detail']
            
            results.append({
                'move': f"Kartu {card.value} di ({r},{c})",
                'score': raw_score,
                'analisis': analisis
            })

    results.sort(key=lambda x: x['score'], reverse=True)
    
    print("\n--- TOP 3 KEPUTUSAN TERBAIK AI ---")
    if not results:
        print("Tidak ada langkah legal ditemukan.")
    else:
        for i, res in enumerate(results[:3]):
            print(f"{i+1}. Posisi  : {res['move']}")
            print(f"   Skor    : {res['score']}")
            print(f"   Analisis: {res['analisis']}")
    
    if len(results) > 3:
        worst = results[-1]
        print(f"\n--- (PEMBANDING) LANGKAH TERBURUK ---")
        print(f"   Posisi  : {worst['move']}")
        print(f"   Skor    : {worst['score']}")
        print(f"   Analisis: {worst['analisis']}")


def setup_skenario_dilema(board):
    """
    SKENARIO 1: THE GREEDY TRAP
    Lawan punya 3 kartu berjejer (Ancaman Menang).
    AI punya 2 kartu berjejer (Godaan Menyerang).
    """
   
    board.place_card(4, 0, Card(5, 'biru'))
    board.place_card(4, 1, Card(6, 'biru'))
    board.place_card(4, 2, Card(7, 'biru'))
    
    
    board.place_card(0, 8, Card(5, 'merah'))
    board.place_card(1, 8, Card(6, 'merah'))

def setup_skenario_stacking(board):
    """
    SKENARIO 2: OVERPOWER / STACKING
    Lawan punya pola menang yang ujung-ujungnya tertutup.
    Satu-satunya cara blokir adalah menumpuk kartu lawan yang lemah.
    """
    
    board.place_card(4, 4, Card(9, 'biru')) 
    board.place_card(4, 5, Card(2, 'biru')) 
    board.place_card(4, 6, Card(4, 'biru')) 
    
    board.place_card(4, 3, Card(1, 'kuning')) 
    board.place_card(4, 7, Card(3, 'kuning')) 

def setup_skenario_winning(board):
    """
    SKENARIO 3: WINNING SHOT
    AI punya kesempatan menang pasti. Lawan juga.
    AI harus prioritas menang daripada blokir.
    """
    board.place_card(0, 0, Card(3, 'merah'))
    board.place_card(0, 1, Card(2, 'merah'))
    board.place_card(0, 2, Card(7, 'merah'))

    board.place_card(8, 0, Card(9, 'biru'))
    board.place_card(8, 1, Card(2, 'biru'))
    board.place_card(8, 2, Card(4, 'biru'))



if __name__ == "__main__":
    ai_hand_default = [Card(9, 'merah'), Card(2, 'merah'), Card(5, 'merah')]
    ai_color = 'merah'
    opp_colors = ['biru']
    
    print("=== LABORATORIUM ANALISIS KEPUTUSAN HEURISTIK ===")
    print("Tujuan: Membedah skor keputusan AI pada 3 skenario kritis.")

    
    jalankan_lab(
        judul_skenario="1. DILEMA SERANG VS BERTAHAN (Level EASY)", 
        setup_board_func=setup_skenario_dilema, 
        ai_hand=ai_hand_default, ai_color=ai_color, opp_colors=opp_colors, 
        level=2 
    )
    
    jalankan_lab(
        judul_skenario="1. DILEMA SERANG VS BERTAHAN (Level HARD)", 
        setup_board_func=setup_skenario_dilema, 
        ai_hand=ai_hand_default, ai_color=ai_color, opp_colors=opp_colors, 
        level=4
    )

    
    jalankan_lab(
        judul_skenario="2. MEKANISME TUMPUK / STACKING (Level HARD)", 
        setup_board_func=setup_skenario_stacking, 
        ai_hand=ai_hand_default, ai_color=ai_color, opp_colors=opp_colors, 
        level=2 
    )

    
    jalankan_lab(
        judul_skenario="3. PRIORITAS KEMENANGAN MUTLAK (Sanity Check)", 
        setup_board_func=setup_skenario_winning, 
        ai_hand=ai_hand_default, ai_color=ai_color, opp_colors=opp_colors, 
        level=2 
    )