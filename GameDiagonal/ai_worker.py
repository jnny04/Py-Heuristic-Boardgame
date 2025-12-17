import math
import os
import time
from copy import deepcopy
from multiprocessing import Pool

from game_models import Board, Card


def _count_sequences_worker(board, color, length):
    """
    Helper (Global) untuk menghitung urutan kartu dengan panjang tertentu.
    """
    count = 0
    directions = [(0, 1), (1, 0), (1, 1), (1, -1)]
    for r in range(9):
        for c in range(9):
            if board.get_card(r, c) and board.get_card(r, c).color == color:
                for dr, dc in directions:
                    is_sequence = True
                    for i in range(1, length):
                        nr, nc = r + i * dr, c + i * dc
                        if not (0 <= nr < 9 and 0 <= nc < 9) or \
                           not board.get_card(nr, nc) or \
                           board.get_card(nr, nc).color != color:
                            is_sequence = False
                            break
                    if is_sequence:
                        count += 1
    return count

def _evaluate_board_weighted(board, ai_color, opponent_colors, difficulty_level):
    """
    (Global) Mengevaluasi papan berdasarkan level kesulitan (pembobotan).
    """
    if difficulty_level == 2: 
        weights = {'ai_3': 10, 'ai_2': 2, 'opp_3': 1, 'opp_2': 1}
    elif difficulty_level == 4: 
        weights = {'ai_3': 20, 'ai_2': 5, 'opp_3': 50, 'opp_2': 10}
    else: 
        weights = {'ai_3': 10, 'ai_2': 2, 'opp_3': 10, 'opp_2': 2}
        
    score = 0
    score += _count_sequences_worker(board, ai_color, 3) * weights['ai_3']
    score += _count_sequences_worker(board, ai_color, 2) * weights['ai_2']
    
    for opp_color in opponent_colors:
        score -= _count_sequences_worker(board, opp_color, 3) * weights['opp_3']
        score -= _count_sequences_worker(board, opp_color, 2) * weights['opp_2']
        
    return score

def _get_possible_moves_global(board, hand, ai_color):
    """(Global) Mendapatkan semua kemungkinan langkah yang valid untuk AI."""
    moves = []
    is_board_empty = all(board.grid[r][c] is None for r in range(9) for c in range(9))

    for i, card in enumerate(hand):
        for r in range(9):
            for c in range(9):
                if is_board_empty:
                    if r == 4 and c == 4:
                        moves.append((i, r, c))
                    continue
                
                existing_card = board.get_card(r, c)
                if existing_card is None and not board.is_connected(r, c):
                    continue

                if existing_card is None or (existing_card.color != ai_color and card.value > existing_card.value):
                    moves.append((i, r, c))
    return moves

def evaluate_single_move(move, board, hand, ai_color, opponent_colors, difficulty_level):
    """
    (Global) Fungsi Sub-Worker untuk Pool.
    """
    card_index, r, c = move
    card_to_play = hand[card_index]
    temp_board = deepcopy(board)
    
    if temp_board.place_card(r, c, card_to_play):
        if temp_board.check_win(ai_color):
            return (10000, move)
        
        is_blocking_win = False
        for opp_color in opponent_colors:
             if board.check_win(opp_color):
                 is_blocking_win = True
                 break
        if is_blocking_win:
             return (9000, move)
        
        score = _evaluate_board_weighted(temp_board, ai_color, opponent_colors, difficulty_level)
        return (score, move)
    else:
        return (-math.inf, move)


def ai_heuristic_worker(board, ai_color, hand, opponent_colors, difficulty_level, result_queue):
    """
    Fungsi worker utama (terpisah dari GUI) yang mengelola Pool.
    """
    start_time = time.time()
    stats = {
        'nodes_evaluated': 0,
        'prunes_count': 0
    }

    possible_moves = _get_possible_moves_global(board, hand, ai_color)
    
    if not possible_moves:
        end_time = time.time()
        total_time = end_time - start_time
        result_queue.put((None, -math.inf, total_time, 0, 0))
        return

    tasks = []
    for move in possible_moves:
        tasks.append((move, board, hand, ai_color, opponent_colors, difficulty_level))
        
    total_tasks = len(tasks)
    stats['nodes_evaluated'] = total_tasks

    results = []

    try:
        
        actual_workers = min(2, os.cpu_count()) 
        chunk_size = max(1, total_tasks // (actual_workers * 4))

        print(f"[INFO] Langkah: {total_tasks}, Total Core: {os.cpu_count()}, Core Digunakan: {actual_workers}, Chunk: {chunk_size}")

        with Pool(processes=actual_workers) as pool:
            results = pool.starmap(evaluate_single_move, tasks, chunksize=chunk_size)

    except Exception as e:
        print(f"Error di multiprocessing Pool: {e}")
        results = []
        for task in tasks:
            results.append(evaluate_single_move(*task))
            
    if results:
        best_score, best_move = max(results, key=lambda item: item[0])
    else:
        best_move = None
        best_score = -math.inf
            
    end_time = time.time()
    total_time = end_time - start_time
            
    result_queue.put((best_move, best_score, total_time, stats['nodes_evaluated'], stats['prunes_count']))