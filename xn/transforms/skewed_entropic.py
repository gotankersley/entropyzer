from functools import lru_cache
from math import ceil, log2
from ..lib.baselib import I
from ..seq import CHAR_CODES, CHAR_INDEXES


@lru_cache(maxsize=None)
def count_with_sum(length, target_sum, alphabet_size):
	"""Counts number of sequences of given length that sum to target_sum."""
	if target_sum < 0:
		return 0
	if length == 0:
		return 1 if target_sum == 0 else 0
	
	count = 0
	# Current char value can be from 0 to alphabet_size-1
	limit = min(alphabet_size - 1, target_sum)
	for val in range(limit + 1):
		count += count_with_sum(length - 1, target_sum - val, alphabet_size)
	return count

def get_combinatorial_rank(sequence, alphabet_str):
	"""
	Calculates the rank of a combinatorial sequence.
	Rule: Ordered by Sum of Indices (Primary) -> Lexicographical (Secondary).
	"""
	n = len(sequence)
	a = len(alphabet_str)
	char_to_val = {c: i for i, c in enumerate(alphabet_str)}
	
	# Calculate target sum of the input sequence
	seq_values = [char_to_val[c] for c in sequence]
	total_sum = sum(seq_values)
	
	rank = 0
	
	# 1. Add count of all sequences with a strictly smaller Sum
	for s in range(total_sum):
		rank += count_with_sum(n, s, a)
		
	# 2. Add count of sequences with the SAME Sum but lexicographically smaller
	current_prefix_sum = 0
	for i in range(n):
		current_val = seq_values[i]
		
		# Check characters smaller than the current one at this position
		for v in range(current_val):
			remaining_sum = total_sum - (current_prefix_sum + v)
			remaining_length = n - 1 - i
			
			if remaining_sum >= 0:
				rank += count_with_sum(remaining_length, remaining_sum, a)
		
		current_prefix_sum += current_val
		
	return rank


def unrank_combinatorial_sequence(rank, N, alphabet_str):
    """
    Converts a rank back into its combinatorial sequence.
    
    Parameters:
    rank (int): The rank to look up (0-indexed)
    N (int): The length of the sequence
    alphabet_str (str): The string of allowed symbols (e.g. "ABC")
    """
    A = len(alphabet_str)
    
    # --- Step 1: Determine the target sum of the sequence ---
    target_sum = 0
    while True:
        # How many sequences of length N exist with this specific sum?
        count_for_sum = count_with_sum(N, target_sum, A)
        
        if rank < count_for_sum:
            # The sequence we are looking for has this target_sum
            break
        
        # Not in this sum bucket; move to the next
        rank -= count_for_sum
        target_sum += 1
        
    # --- Step 2: Determine the characters one by one ---
    sequence = []
    current_remaining_sum = target_sum
    
    for i in range(N):
        # Try setting the current position to 'A' (val=0), then 'B' (val=1), etc.
        for val in range(A):
            remaining_len = N - 1 - i
            needed_sum_for_rest = current_remaining_sum - val
            
            # Check if it's possible to complete the sequence with this choice
            # The remaining characters can sum to at most (remaining_len * max_val)
            max_possible_sum = remaining_len * (A - 1)
            
            if needed_sum_for_rest < 0 or needed_sum_for_rest > max_possible_sum:
                ways = 0
            else:
                ways = count_with_sum(remaining_len, needed_sum_for_rest, A)
            
            if rank < ways:
                # We found the correct character for this position
                sequence.append(alphabet_str[val])
                current_remaining_sum -= val
                break
            else:
                # The character is not this one; skip all sequences starting with it
                rank -= ways
                
    return "".join(sequence)


def str_to_vals(s):
	vals = []
	for i in s:
		vals.append(CHAR_INDEXES[i])
	return vals	
	

def unrank(seqRank, maxSym, seqLen): 
	alpha = CHAR_CODES[:maxSym]
	strSeq = unrank_combinatorial_sequence(seqRank, seqLen, alpha)
	valSeq = str_to_vals(strSeq)

	return valSeq
	
def rank(seq, maxSym):
	alpha = CHAR_CODES[:maxSym]
	alphaSeq = []
	for s in seq:
		alphaSeq.append(CHAR_CODES[s])
	rank = get_combinatorial_rank(alphaSeq, alpha)
	return rank